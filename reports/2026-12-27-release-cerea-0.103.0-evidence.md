# Release evidence: Cerea 0.103.0

- **Date:** started 2026-12-27.
- **Status:** DRAFT, and the test plan. Nothing here has been run yet, and there is no release go. Each line of the plan gets its result: passed, failed, or not run.
- **Commit to test:** PENDING, main once the last two pull requests are in.
- **Gateway:** Pystino 0.51.1, see [its evidence](2026-12-27-release-pystino-0.51.1-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| [#938](https://github.com/paoloviviani/Cerea/pull/938) | Calls to another computer follow the calling session's step and the user's agents (coordination) row ([ADR 0121](../docs/adr/0121-relayed-coordination.md), C442). |
| [#939](https://github.com/paoloviviani/Cerea/pull/939) | Settings, Resources and Administration: a list, one topic per screen ([ADR 0175](../docs/adr/0175-settings-one-topic-per-screen.md), C441). |
| [#940](https://github.com/paoloviviani/Cerea/pull/940) | A message sent while helpers work moves them to the background ([ADR 0143](../docs/adr/0143-background-tasks-for-the-chat.md), C443). |
| [#941](https://github.com/paoloviviani/Cerea/pull/941) | Models and knowledge bases as plain rows. PENDING, not merged. |
| PENDING | Connectors, skills, projects and schedules as rows. Not merged. |
| release PR | Version, pins, notes. PENDING |

## Test plan

The test stack is separate from the live one. It starts on the published 0.102.0 with seeded data and two separate computers that run galopin and opencode 2.6.0. "Real" needs a real model; the rest runs with a scripted one.

### A. Upgrade

| # | Check | Model | Result |
|---|---|---|---|
| A1 | 0.102.0 to 0.103.0, back, and forward again, on the same data: sign-in, chats, sessions, files, knowledge, schedules, settings | scripted | PENDING |
| A2 | galopin's upgrade by command on one computer and by the button on the other | scripted | PENDING |
| A3 | The new galopin with Cerea 0.102.0 after going back: calls between computers show a card, and an answered card works | scripted | PENDING |

### B. Calls between two computers

| # | Check | Model | Result |
|---|---|---|---|
| B1 | Plan refuses, and nothing reaches the other computer | scripted | PENDING |
| B2 | Ask: read, message and start each show one card with the full text; Allow once runs it once, Reject sends nothing | scripted | PENDING |
| B3 | Allow: read, message and start run with no card; the message says it was allowed by the user or their permissions; the started session is on Ask | real | PENDING |
| B4 | Auto, row on Runs: no card. Row on You: a card | real | PENDING |
| B5 | Auto, row on Reviewer, with a live reviewer model: a harmless message goes through; a harmful one comes to the user; one too long to read comes to the user | real | PENDING |
| B6 | One computer on the 0.102.0 galopin, in both directions: a card | scripted | PENDING |
| B7 | A step set on the computer itself: a card. A schedule saved before the update: a card; saved again: none | scripted | PENDING |
| B8 | The step lowered from Allow to Ask just before a call: a card, after at most the documented delay | scripted | PENDING |
| B9 | The other computer offline, and the user's switch off: a clear refusal, no card left behind | scripted | PENDING |
| B10 | Listing never asks | scripted | PENDING |

### C. Messages while helpers work

| # | Check | Model | Result |
|---|---|---|---|
| C1 | Two helpers and a research run at work, then a message: all move, the message is answered at once, each result comes back once | real | PENDING |
| C2 | A second message right after the first; Stop during the move | real | PENDING |
| C3 | At the limit on background tasks: none moves, the cards say why, the message is answered later | scripted | PENDING |
| C4 | Background access off, and background tasks off for everybody: as C3 | scripted | PENDING |
| C5 | A helper waiting for approval holds the message, its siblings move; it moves once answered | scripted | PENDING |
| C6 | A connector's call in flight ends first, and is made once | scripted | PENDING |
| C7 | No button left on the card; the API route behind it still answers | scripted | PENDING |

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
| E1 | The agent cases of the last release, once | real | PENDING |
| E2 | A chat with web search, a document, a picture and a schedule | real | PENDING |
| E3 | A coding session on each computer: edit, command, stop | real | PENDING |
| E4 | The extension: connect, Use in my chats, one page read | real | PENDING |
| E5 | Two users created right after one another in the console can both sign in. Seen once while the stack was set up, on 0.102.0: the second could not until the sign-in service was restarted. Find the cause | | PENDING |
| E6 | Logs of all services, read for errors | | PENDING |

## Risks known before the test

- **A call to another computer can now run without asking.** A session on Allow, or on Auto with the row on Runs, can message a session on Allow there. The notes say so first, with the ways to keep a card.
- **A change in Administration made with a switch applies at once,** with no Save to think again.
- **galopin must be updated on both computers** for the first point.

## Will not be covered here

A real phone, a real Mac, and a sign-in through a real identity provider. Safari itself is not available; WebKit on Linux is the nearest.

## Before any upgrade of a live stack

A sign-in through its real identity provider, a sign-in to a Google or Microsoft connector, and one call between two real computers.
