# Release evidence: Cerea 0.100.0

- **Date:** 2026-12-25, written before the tag; "The release itself" was added afterwards.
- **Status:** released on 2026-12-25 from `2616c7025`, the merge of #901.
- **Owner go:** 2026-12-25, 11:13 UTC, for this release and Pystino 0.49.0. The upgrade of the live stack is not part of it.
- **Release pull request:** [#901](https://github.com/paoloviviani/Cerea/pull/901), the version, the pins and the notes on top of the pull requests below, and no other code. After `162aa2ad9` only the notes changed.
- **Tested commits:** images of `162aa2ad9`; of `efce3af94` (#898), which lacks only #900 and the version; and of main `d6aae77d0`, without #898, #899 and #900. The checks are listed by image.
- **Gateway used:** Pystino main `0fa3a7fd`, the code of [0.49.0](2026-12-25-release-pystino-0.49.0-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| #891, #897 | A message sent while a reply is written waits, or is read at the next step ([ADR 0172](../docs/adr/0172-steering-chats.md)). |
| #889 | Chat titles are written by the chat's own model or a public one. |
| #896 | galopin runs no browser of its own. |
| #899 | Quotas are shorter. |
| #900 | Creating a schedule from a chat follows Ask, Allow or Auto. |
| #898 | Found in this test: agents in an existing cloud environment had no browser after the update, and Escape in a menu of the message box also stopped the reply. Also a fix for a test that failed by chance. |

## Verified

### On the images of the release code (`162aa2ad9`)

- **Schedules from a chat,** with a scripted model and a scripted reviewer: Allow makes the schedule at once. Ask shows a card, and the schedule exists only when it is accepted. Auto makes it when the reviewer is sure and shows the card when it is not. A fourth running schedule in one chat is refused.
- **13 agent cases with a scripted model:** long tool chains, helpers, approvals, stop and background work. All passed. On `efce3af94` three of them (chain, follow-up, helper) had found no connector tools: the test had just put another connector on the same address, and Cerea keeps a tool list for a minute. The test now waits.

### On the images of `efce3af94`

- **Upgrade from the published 0.99.0, back, and forward again,** on the same data. Users stayed signed in, stored grants refreshed, sign-in to chat and console and sign-out passed each time, and no collection or table lost documents. Going back needs no database step.
- **Sign-in, refresh and sign-out** with Keycloak on another address, and with a stand-in that refuses escaped client credentials, as GitLab does. With Valkey stopped, sign-in to chat and console and sign-out only.
- **A full coding session** on a paired computer with the real opencode: a connector call, a kept and shared file, an edit written back, an outdated edit refused. Its first run failed because the test used a computer that was no longer connected. The galopin was built from the new code but carried the version 0.99.0.
- **The cloud environment image:** the checks of the image workflow, run by hand.
- **Quotas in Chromium** (**Settings → Usage**), light at 1440 and 390 pixels and dark at 320, with three rules and real counts: one line each at 1440; on the phone sizes two of the three put the figures on a second line. Nothing cut off.
- **Escape:** a component test, which fails without the fix.

### On the images of main `d6aae77d0`

- **Messages during a reply, in Chromium** with a slow scripted model: edit, cancel, several at once, **Stop and send**, Stop and a failed reply giving the text back, page closed or reloaded, two windows, attachments, a deleted chat, phone size, dark, keyboard only. No message was lost or sent twice. **At the next step:** several at once, with a file, during a code run, reload in the middle, order in the transcript.
- **Titles:** own model, chosen public model, a chosen model made private, **Regenerate title**.
- **Updating galopin on a computer with its old browser:** the browser leaves the connectors, another connector and the sign-ins folder stay, and `disable --remove-profile` deletes the folder.
- **A cloud environment's volume from the published 0.99.0 image:** Chromium did not start. With an image that has the fix of #898, built before that commit, it does, and the 0.99.0 image still works afterwards.
- **General use:** send, stop, regenerate, edit, archive, projects, knowledge.

### With a real model (`chat-multimodal`), on images of `efce3af94`, with the document service of 0.99.0

Run by another Claude session on a separate test stack, as it reported:

- **Agent cases:** 9 of 13 passed. In three (helper, helper with an approval accepted and declined) the model did not call the tool, so they show nothing. One failed: the case wanted every helper to be stopped by Stop, but one of the two had already finished. The test was corrected and passes with the scripted model; it was not run again with the real one.
- **Messages at the next step:** an extra wish, a side question, a replaced task and a long text without tools, all four passed.
- **A picture in a native document,** exported to Word and to PDF: the picture is in both files. The PDF page was not looked at.
- **A recipe page to a Word file with its main picture:** no approval card.
- **Titles:** all 36 test chats got one from the model.
- **Usage:** one line, **Everyone**, with the usage page switched on for the test (the homelab preset has it off). Its meter stayed at 0, because that stack had quotas switched off, as the homelab preset does; with quotas on, a new rule shows earlier use at once.
- No error was seen in the chat's log, but the log of the test runs was lost when the container was recreated.

## Known faults, not fixed

Backlog C408. The ones users may meet: the first letters typed right after a new chat's first message can be lost while the page opens the chat, and in some menus outside the message box Escape still also stops the reply. Both are older than this release.

## Not verified

- The desktop app on a computer that had galopin's own browser, and any Mac.
- Safari, Firefox and a real phone.
- The quota popup of an agent session in a browser, and Escape in the message box's menus in a browser after the fix (component tests only).
- An approval card while a message waits; question cards were used.
- A restart of the server while a message waits, and several chat replicas.
- Helpers with an approval, and schedules made from a chat, with a real model.
- A real GitLab sign-in on this version, and Google's and Microsoft's.
- A page of 0.99.0 left open during the upgrade. The notes ask users to reload.

## Risks

- Sending during a reply changes the most used screen. A fault that shows only with a real model's timing would appear there. Going back to 0.99.0 is putting its kit files back; a message still waiting is then not sent.
- A computer without a screen, and Firefox and Safari, lose browser use, by decision.
- An installation that used `TASK_MODEL` for titles must set `TITLE_MODEL`. The notes say so.

## The release itself

Another Claude session ran the release. As it reported, `release.sh` printed `released v0.100.0`, and the sign-in on a fresh kit with the published images and the upgrade check from 0.50.0 passed.

Checked again afterwards:

- Every workflow on `2616c7025` passed, the contract check on the release pull request ran against the published Pystino 0.49.0, and the merged code is the same as the pull request's last commit.
- The tag `v0.100.0` and the `stable` branch point at `2616c7025`. The [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.100.0) has `openapi-v3.json` and the desktop builds for Linux, Apple silicon and Intel. The builds were not opened.
- The six images of the release can be read without a login.

## Before any upgrade of a live stack

A sign-in through its real GitLab, and a sign-in to a Google or Microsoft connector.
