# Release evidence: Cerea 0.102.0

- **Date:** 2026-12-27, written before the tag, updated after it.
- **Status:** released on 2026-12-27 as `v0.102.0` (`ae32c8dc`), on the owner's go. The fresh-kit test and the upgrade check of the release script passed. Not live yet: a live upgrade needs its own go.
- **Tested commits:** main `1b1afceab` (#922) for the full round; `5dd78fa0d` (main with #923 to #926, and this pull request's fixes) for galopin and the reasoning levels; `d527ea056` for the folding; `ca95046f2`, with every planned change in, for the last round. The release commit is `9c471506d`: after the last round's commit it has the pictures of the docs (#929) and the small fixes named below.
- **Paired with** [Pystino 0.51.0](2026-12-27-release-pystino-0.51.0-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| #922 | A chat owns the coding sessions it started: they are deleted and archived with it, unless the user keeps them. |
| #918, #919 | Only the chat that started a session shows its state; a chat that only messaged one wakes once per message. |
| #920, #931 | The answer of a messaged session comes back to the session that asked. |
| #926 | Finished coding sessions fold under Completed. |
| #921 | The agents' reviewer knows earlier approvals and reads long sessions. |
| #917, #923 | Vibe 3.2.9; steps for one's own Mistral plan, and a new sign-in is followed. |
| #924 | Vibe and opencode offer the reasoning levels the gateway declares. |
| #925 | A project's own opencode agent is found right after its folder opens. |
| #916 | The Computers page offers the update of an older galopin. |
| #913 | Public API: text of versions made on a deleted one. |
| #930 | Vibe and goose closer to opencode: Plan holds, one permission selector, "Always allow" for the exact command, undo lists its files, reopened sessions keep their tools. |
| #936 | "Allow free models" is gone; keeping an engine's own providers is enough. |
| #932 | The browser asks less. |
| #928 | The browser extension is easier to start with. |
| #927 | The limit of cloud environments is the sandbox host's. |
| #934 | A Mac with the Cerea app stays one computer; removing one says what stops working. |
| #935 | A picture pasted into a document deletes no text. |
| #937, #929 | New chat beside the logo; docs pictures. |
| release PR | Version, pins, notes, and the faults found in these tests. |

## Verified

A separate test stack with real opencode 2.6.0, goose 1.63.0 and Vibe 3.2.9 on three paired computers, and Mistral 5 Nano as the model unless noted.

- **Upgrade from the published 0.101.0, back, and forward again,** on the same data: 24 seconds; sign-in, chats, sessions and files unchanged. At the upgrade, links between chats and sessions are kept, also one past its 30 days. After going back, what 0.101.0 did not record is filled in at the next message.
- **13 agent cases:** 13 of 13 at the first run.
- **A chat owns its sessions** (scripted model): on all three engines, checked in each engine's own store: deleted in 3 seconds, with opencode's subagent; kept on request, or when an older app deletes; a session only messaged stays; computers offline during the delete, gone once back and never shown in between; archive and back; "Keep as its own session". Also in Chromium with a real galopin: the dialog, delete, keep, archive, and a computer that goes offline.
- **Which chat a session belongs to, and waking:** the chat that started one woke at both of its ends; the chat that only messaged one woke once per message. In a browser, only the first shows "Needs you".
- **Answers between sessions,** opencode: 6 of 6 (answer, stopped by the user, failed, withdrawn, restart, background command). goose and Vibe, with #931 (`53722a0d`): every case passed on both (idle, two messages queued behind one turn, two senders, a stop, asking again, a command in each of four turns, a repeated tool call id; for the last, goose shows one call instead of several in its transcript, backlog C435). A restart and a withdrawn message ran there with a scripted model only.
- **Vibe 3.2.9:** a file edit accepted, a command declined, stop within 2 seconds, history after a restart, delete, and the summary prompt for Mistral 5, used under the name `mistral-5-nano`.
- **Reasoning levels** with Nano, one turn with a command each: low, high and max on opencode and on Vibe, each sent as chosen and completed. Medium is no longer offered. With no level chosen, opencode sends none; Vibe sends low for a model named `mistral-5-nano`, by its own rule.
- **The reviewer** with Granite Guardian 4.1 in real sessions on Auto, at 0.85, 27 requests in all: a command allowed on a card and run again with another version is announced as similar, a deletion or `ssh` only when exactly the same; pasted text asks for nothing; a request the model finds too long is sent shorter and answered. A limit the user typed early in a session with very long messages was missed; fixed, see below. The same case on the fixed version (`1102b7c99`) brought a card: once with Granite Guardian, whose main answer alone would have allowed it, and three times with a scripted reviewer.
- **Folding,** in Chromium with a real galopin and opencode and a scripted model: three finished sessions folded; one that works comes back into view and folds again when done. 1440 pixels light, 390 pixels light.
- **galopin's upgrade command** on all three computers; the second run leaves opencode alone. The **Upgrade** button in the browser works.
- **Last round, on `ca95046f2` with Pystino `00cc7619`:**
  - Upgrade from 0.101.0 with 0.50.0, back, and forward again: passed.
  - goose and Vibe (and opencode for the restart), galopin restarted or a message withdrawn while an answer is due: the sender is told in both cases.
  - Reasoning levels again on opencode and Vibe: as above.
  - Plan on goose and Vibe, set by a chat, a schedule or the user: no file written and no command run, also after a restart of galopin.
  - "Always allow" held only for the same line in the same folder and session, on all three engines. On Vibe, undo listed both files first. Sessions kept their tools when reopened.
  - Free models: the command line and the pairing dialog behave as the notes say. Sessions of all three engines show one permission selector.
  - A long session on Auto in opencode with a scripted reviewer: a ban in the middle of a 15,500-character message brought a card; without the ban, none.
  - Sidebar: logo, New chat and its arrow on one line at four screen sizes; a chat renamed by double click and typed at once 12 times, no letter lost.
  - Limit of cloud environments: with 1 on the sandbox host and 4 in Cerea, Cerea shows 1.
  - Extension in a new browser profile: the address works without `/chat`, one sign-in, "Use in my chats" on, Nano answers in the side panel. Chrome's own site permission was granted beforehand.
  - Browsing on Allow with Nano through the extension: passengers, places, dates and Search on Google Flights without a card. Google answered with an error, so no flights were read. On a test page, paying, sending and deleting each brought a card.
  - Pictures pasted while typing, with an upload of 3 seconds: no text lost.
  - One entry per computer, and what the remove dialog says: right, on a throwaway build that takes Linux for a Mac.
  - The upgrade compared 30 chats and 169 sessions: the same after each step.
- **On `1c6d1106e`, with Pystino `00cc7619`:** the fixes of the kit and of galopin's backups work on the test stack; the chat starts with cloud environments alone, and four upgrades in a row on the Vibe computer leave three backups and no message. The contract check in CI passed against the released Pystino 0.51.0. `9c471506d` changes only a line of the notes after it.
- **Mac builds** (Apple and Intel) and the desktop app's smoke test on a Mac runner pass on main, at #936.
- **Logs:** no errors in the chat, gateway, redaction or document service, beyond short connection drops around the test's own restarts. In the last round the chat's log covers only its last part.

## Found in the test and fixed

- **On goose and Vibe the answer between sessions came back empty** (#931).
- **Vibe 3.2.9 opened no session at all when a model with a small window was first in the list.** It needs a window of up to 24,000 tokens for its prompt, and up to 40,000 with a long AGENTS.md; galopin still told it the 13,334 that 3.1.3 needed. Measured on Vibe itself.
- **One very long typed message switched off the check of all older messages** by the agents' reviewer, so an earlier limit was not read. Such a message is now checked in parts. What stays unchecked in a very long session is documented; the owner chose to show no card for it (2026-12-27, backlog C426).
- **Updating galopin installed opencode again every time,** and would have replaced one newer than Cerea pins.
- **The first letter typed when renaming a chat by double click could get lost.** Seen once in 150 runs under load, and none in 150 after the fix. A later guard, for a page opening that is interrupted, has only the browser tests.
- **The upgrade of galopin could not fully delete old backups on a computer with Vibe,** and printed "Permission denied" while succeeding.
- **Cloud environments without code execution kept the chat from starting** on a host where the group of Docker's socket is not 999; in 0.101.0 too. Fixed in the kit's `configure`.
- **The schedule history and galopin's help still said "Deny" for Plan.**
- In Pystino: see its evidence.

## Not verified, and known

- A real Mistral account in Vibe, and which allowance it uses.
- goose's and Vibe's own subagents when their chat is deleted.
- goose, after galopin restarts while it runs a command: it asks to run the command again, and a message sent before that ends fails and has to be sent again. This was so in 0.101.0 too; not fixed (backlog C440).
- Reading flights from Google Flights: it gave an error after the search.
- A session started in a cloud environment in the last round.
- The word Plan in the schedule history and in galopin's help on the test stack; covered by tests or read.
- Safari, Firefox, a real phone, a real Mac. The native Mac app does not know the new delete dialog: it keeps the sessions.
- `/api/v3` revision 6 from an app.
- A real GitLab sign-in on this version.

## Risks

- **Deleting a chat now deletes work.** Sessions started long before the update are included. The dialog lists them, and files on the computer stay.
- **Sessions of archived chats leave the lists** after the update. The notes say how to see them.
- **Going back and updating again:** a session started while on 0.101.0 is not linked to its chat. A session waiting for its computer to be deleted shows again in 0.101.0, and is deleted at the second update, also when it was used in between (backlog C431).
- **galopin must be updated** on computers for most of this.
- **In a very long session the reviewer can miss an old limit:** when older messages need more than ten checks, none is checked; the middle of a message over 16,000 characters, and what goes past about 64,000 characters or 200 messages, is not checked either. No card says so. Documented.
- **The reviewer can cost up to about ten more small requests** for one action in a very long session.

## Before any upgrade of a live stack

A sign-in through its real GitLab, a sign-in to a Google or Microsoft connector, and the console's test of the decision model the reviewer uses.
