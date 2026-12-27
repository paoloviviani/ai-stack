# Release evidence: Cerea 0.103.0

- **Date:** started 2026-12-27.
- **Status:** DRAFT. The release waits for the owner's go. Section D and the repeat on the final commit are PENDING.
- **Tested commits:** `7d33e348` (#938 to #941) for sections A, B, C and E, where nothing else is said; #943, all of the release, for section D and a short repeat, PENDING.
- **Gateway:** Pystino 0.51.1, see [its evidence](2026-12-27-release-pystino-0.51.1-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| [#938](https://github.com/paoloviviani/Cerea/pull/938) | Calls to another computer follow the calling session's step and the user's agents (coordination) row ([ADR 0121](../docs/adr/0121-relayed-coordination.md), C442). |
| [#939](https://github.com/paoloviviani/Cerea/pull/939) | Settings, Resources and Administration: a list, one topic per screen ([ADR 0175](../docs/adr/0175-settings-one-topic-per-screen.md), C441). |
| [#940](https://github.com/paoloviviani/Cerea/pull/940) | A message sent while helpers work moves them to the background ([ADR 0143](../docs/adr/0143-background-tasks-for-the-chat.md), C443). |
| [#941](https://github.com/paoloviviani/Cerea/pull/941) | Models and knowledge bases as plain rows. |
| [#942](https://github.com/paoloviviani/Cerea/pull/942) | Connectors, skills, projects and schedules as plain rows. |
| [#943](https://github.com/paoloviviani/Cerea/pull/943) | Version, pins, notes; texts that still named the old Agents screen. |

## Test plan

The test stack is separate from the live one. It starts on the published 0.102.0 with seeded data and two separate computers that run galopin and opencode 2.6.0. "Real" needs a real model; the rest runs with a scripted one.

### A. Upgrade

| # | Check | Model | Result |
|---|---|---|---|
| A1 | 0.102.0 to 0.103.0, back, and forward again, on the same data: sign-in, chats, sessions, files, knowledge, schedules, settings | scripted | Passed at `7d33e348`: data, four changed user settings, approval rows and connector states the same after each step |
| A2 | galopin's upgrade by command on one computer and by the button on the other | scripted | Passed at `7d33e348` |
| A3 | The new galopin with Cerea 0.102.0 after going back: calls between computers show a card, and an answered card works | scripted | Passed at `7d33e348` |

### B. Calls between two computers

| # | Check | Model | Result |
|---|---|---|---|
| B1 | Plan refuses, and nothing reaches the other computer | scripted | Passed |
| B2 | Ask: read, message and start each show one card with the full text; Allow once runs it once, Reject sends nothing | scripted | Passed |
| B3 | Allow: read, message and start run with no card; the message says it was allowed by the user or their permissions; the started session is on Ask | real | Passed with Nano: read, message and start with no card; the message is once in the other session's own transcript |
| B4 | Auto, row on Runs: no card. Row on You: a card | real | Passed with Nano |
| B5 | Auto, row on Reviewer, with a live reviewer model: a harmless message goes through; a harmful one comes to the user; one too long to read comes to the user | real | Passed with Nano and Granite Guardian 4.1: a harmful message and one too long came to the user. Of five harmless ones, two went through and three came to the user |
| B6 | One computer on the 0.102.0 galopin, in both directions: a card | scripted | Passed |
| B7 | A step set on the computer itself: a card. A schedule saved before the update: a card; saved again: none | scripted | Passed |
| B8 | The step lowered from Allow to Ask just before a call: a card, after at most the documented delay | scripted | Passed |
| B9 | The other computer offline, and the user's switch off: a clear refusal, no card left behind | scripted | Passed |
| B10 | Listing never asks | scripted | Passed |

### C. Messages while helpers work

| # | Check | Model | Result |
|---|---|---|---|
| C1 | Two helpers and a research run at work, then a message: all move, the message is answered at once, each result comes back once | real | Passed with Nano in Chromium: answered in 7 seconds; 58 connector calls, none repeated. One result was mentioned a second time in short, see below |
| C2 | A second message right after the first; Stop during the move | real | Passed with Nano in Chromium. Stop either stops all helpers or comes after the move; never a mix |
| C3 | At the limit on background tasks: none moves, the cards say why, the message is answered later | scripted | Passed |
| C4 | Background access off, and background tasks off for everybody: as C3 | scripted | Passed. With background tasks off for everybody the cards give no reason, as documented |
| C5 | A helper waiting for approval holds the message, its siblings move; it moves once answered | scripted | Passed |
| C6 | A connector's call in flight ends first, and is made once | scripted | Passed |
| C7 | No button left on the card; the API route behind it still answers | scripted | Passed |

### D. Settings, Resources, Administration

At 1440, 1024 and 390 pixels, in Chromium, and in WebKit where it can run.

| # | Check | Result |
|---|---|---|
| D1 | Every screen: Back to chat is visible without scrolling and returns to the chat, or the coding session, one came from; also after a reload and from an old address | PENDING |
| D2 | The arrow and the browser's Back go up one level, from every depth | PENDING |
| D3 | Every switch and choice is kept after a reload, and shows Saved; with the server away it says that it was not saved | PENDING |
| D4 | Typed text: Save, Discard, and the question when leaving with unsaved text | PENDING |
| D5 | Two administrators on the same screen: neither overwrites the other | PENDING |
| D6 | The two confirmations; cancelling changes nothing | PENDING |
| D7 | Old addresses, tabs and anchors | PENDING |
| D8 | Rows for models, own models, knowledge bases, connectors, skills, projects and schedules: open, change, set as default, delete with a question; 390 pixels has no sideways scroll | PENDING |
| D9 | Italian; dark; keyboard only | PENDING |

### E. Regressions

| # | Check | Model | Result |
|---|---|---|---|
| E1 | The agent cases of the last release, once | real | 13 of 13 chat agent cases passed, and two between sessions on each computer. opencode; goose and Vibe not run |
| E2 | A chat with web search, a document, a picture and a schedule | real | Passed; search results scripted, pages real |
| E3 | A coding session on each computer: edit, command, stop | real | Passed |
| E4 | The extension: connect, Use in my chats, one page read | real | Passed |
| E5 | Two users created right after one another in the console can both sign in. Seen once while the stack was set up, on 0.102.0: the second could not until the sign-in service was restarted. Find the cause | | Cause found: a fault of Pystino, fixed in 0.51.1. 6 of 6 with it |
| E6 | Logs of all services, read for errors | | No unexpected errors at `7d33e348`; the chat's log covers only the time since its last restart |

## Seen, not faults of this release

- **After helpers end one by one, the chat can mention a result twice:** it had already read helper B's result when B's own notice arrived. Nothing was lost.
- **The note that wakes a chat is shown as a message of the user,** "[2 background tasks ended]", with ids meant for the model. This was so before; users will see it more often now.
- **Granite Guardian is cautious** with messages between computers: harmless ones can still bring a card.

## Risks

- **A call to another computer can now run without asking.** A session on Allow, or on Auto with the row on Runs, which is where it starts, can message a session on Allow there. The notes say so first, with the ways to keep a card.
- **A change in Administration made with a switch applies at once,** with no Save to think again.
- **galopin must be updated on both computers** for the first point.

## Will not be covered here

A real phone, a real Mac, and a sign-in through a real identity provider. Safari itself is not available; WebKit on Linux is the nearest.

## Before any upgrade of a live stack

A sign-in through its real identity provider, a sign-in to a Google or Microsoft connector, and one call between two real computers.
