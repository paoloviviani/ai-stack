# Release evidence: Cerea 0.96.0

- **Date:** 2026-12-22. Release commit: `7619e0e71` ([#794](https://github.com/paoloviviani/Cerea/pull/794)).
- **Tested commits:** the scripted tests ran on an image of the merged code before the release commit (`5e6d1cb04`, a test merge with the same application code). The real-model run used the first release commit, `ace160e8e`. What came after changes only the Pystino pin, the release notes, the documentation and where notices show (#800). The final run used `037f1690f` with Pystino `5e156308`; after `037f1690f` only a release note changed.
- **Owner go:** 2026-12-22, 12:58 UTC: "I want you to finalize the follow-up release as fast as you can", and 13:05 UTC: "yes please, full steam". The second answered a message that read the first as the go to release once the tests pass. The upgrade of the live stack is not covered by this go.
- **Status:** released on 2026-12-22. Written before the tag; "The release itself" was added afterwards.
- **Pins:** [Pystino 0.46.1](2026-12-22-release-pystino-0.46.1-evidence.md), to be released just before. Galopin and the desktop app have no code change since 0.95.1.

## What is in it

| PR | Summary |
|---|---|
| [#780](https://github.com/paoloviviani/Cerea/pull/780) | One agent loop for the chat turn, its sub-agents and background tasks (ADR 0164). The loops reach their tools through the run's grant (ADR 0166 step 3). No intended change for users. |
| [#782](https://github.com/paoloviviani/Cerea/pull/782) | A stored transcript of each sub-agent, shown in the side pane. New limits per sub-agent: 100 tool calls, 30 minutes, no token limit, 20 pages with each page-reading tool (ADR 0143, amended). Stop now reaches an answer that resumed on the server, and a sub-agent keeps the connector tools it loaded. |
| [#783](https://github.com/paoloviviani/Cerea/pull/783), [#798](https://github.com/paoloviviani/Cerea/pull/798) | Notes, pictured signatures and form filling in the PDF pane, saved as a new version of the file and readable by the assistant (ADR 0168 step 2). #798 fixes text notes, which #783 alone saved broken. |
| [#792](https://github.com/paoloviviani/Cerea/pull/792), [#797](https://github.com/paoloviviani/Cerea/pull/797) | Background patterns: no box behind the answers, nor behind the search on the Chats page. Text fields and dropdowns that use the shared styles show focus on their border. |
| [#793](https://github.com/paoloviviani/Cerea/pull/793) | Browser extension for Chrome and Edge (ADR 0149), loaded by hand. |
| [#800](https://github.com/paoloviviani/Cerea/pull/800) | "Response ready" notices show under the header in windows less than 1728 pixels wide. In the extension's side panel they covered Send and Stop, which the release test found. |
| [#794](https://github.com/paoloviviani/Cerea/pull/794) | The release commit. It also stops counting test data as a change of galopin, which would have asked every paired computer to update for nothing. |

There is no new setting, no change to the kit's compose file apart from the pins, and no database migration. There is one new collection, `subAgentTranscripts`, with one index, which the chat creates at start.

## Verified

### On the combined code

- **CI with the full end-to-end suite:** [passed](https://github.com/paoloviviani/Cerea/actions/runs/51096957869) on `c6b818dec`, the last commit of the release pull request. The jobs of the document service and the browser runtime were skipped there, because nothing in them changed. In the separate desktop workflow the Linux build passed, and the three macOS jobs were cancelled because GitHub had no machine for them.
- **Independent reviews** of the combination and of the release commit found no blocker. The second completed the release notes: what the browser extension needs from an operator's own proxy and identity provider.
- **Real model.** Mistral 5 Nano on a separate stack, with the image built from `ace160e8e`, in 13 cases: a chain of 25 tool calls, a follow-up question, one and two sub-agents, approve and deny in the chat and in a sub-agent, Stop in the chat, in a sub-agent and after an approval, and background tasks. All 13 passed. One, denying a call in a sub-agent, passed on the second try: the first time the model never made the call. An earlier run, before the fixes in #782, had failed the case of Stop after an approval.
- **Scripted model,** the same 13 cases with a stand-in for the model: all passed.
- **The final code with Pystino 0.46.1's code:** the 13 cases with the scripted model, sign-in with both kinds of provider, the agent session and sign-in without Valkey passed again, on images of Cerea `037f1690f` (only a release note changed after it) and of Pystino `5e156308` (#135 before its last change, which only leaves out providers of disabled groups). The agent session's first run stopped on an error while the test script read its own log; it passed when repeated.
- **PDF notes with the real model:** a highlight with a comment and a text note were saved as version 2, and Nano repeated both texts exactly.
- **PDF editing in a browser,** desktop and phone size in Chromium: text notes, a second note on the saved version, a page rotated by 90 degrees, a zoomed page, and highlight, drawing, typed signature, image and form fields together. Every text note was saved where it was placed, with its complete text. Signed and encrypted files stay read-only.
- **Browser extension,** the unchanged folder in Chromium with a real Keycloak sign-in and a scripted model: device sign-in, the connector switch, the chat in the side panel, and opening and reading pages. The approval card came before a form was submitted. Nothing was sent while it waited or after Deny, and exactly one request after Allow. A tab outside the group is invisible to the assistant. Stop, Cancel on the debugging bar, sign-out and Remove work.
- **Sign-in, token refresh and sign-out,** with a provider on another address: with Keycloak, and with a stand-in that refuses escaped client credentials, as GitLab does.
- **An agent session** with a paired computer: a connector call, a kept copy of a file, and an edit written back. A file that was not shown and an outdated edit are refused.
- **With Valkey stopped,** sign-in to chat and console still works.
- **Ownership:** the conversations, settings, projects and memories of users with a gateway id are all filed under that id. Only the one test user without one keeps the local id.
- **Upgrade from the published 0.95.1:** `upgrade-check.sh` on images built from main (`d251fbbaf`, all the application code of the release but #800): the new version starts, the user signs in again, and the seeded chat with its attachment, knowledge base and project are intact. The re-key record says done, with nothing left over. The gateway in this run was 0.46.0, built from its source.
- **Going back to 0.95.1 and forward again** on the same database, with an earlier build of the combined code, before #793 and #798 were in it: a chain of tool calls, a follow-up, an approval in a sub-agent and Stop work on 0.95.1, and the transcripts are still there afterwards.

### On each pull request alone

**CI passed on the last commit of #780, #782, #783, #792, #793, #797 and #798**, apart from one macOS job of #793 that GitHub cancelled because no machine took it. #800 went into the release branch while its own CI was still running, so the CI of the release pull request covers it.

The rest of this section is what the authors report, in the pull requests or in messages to the release. It was not repeated for this report.

- **#780:** the 266 tests that pin the old loops' behaviour pass with no pin file changed. An independent review compared the old and new loops on about 19,000 random scripted runs and found no difference in requests, updates or results. A second review covered the tool access.
- **#782:** some pins were changed on purpose, for the new limits; the pull request lists them. Independent reviews found nothing that blocks it; a few lines changed after the last one were not reviewed again.
- **#783:** two separate reviews found 19 defects, all fixed. A third checked the merge with main after 0.95.0 and found nothing. The PDF browser tests passed 27 of 27 against the built server, and 17 of 17 against the production image under `/chat`; that second run was before the merge with main.
- **#792:** a new browser test covers the three patterns, light and dark, in the chat, on the Chats page and in an agent session. Text contrast was computed for Glow and Bold and measured from pixels for Starlight, at 4.5:1 or more. Starlight's small dots are left out of that measurement.
- **#793:** in CI, one browser suite runs the built app with the real extension and stand-ins for the identity provider and the model. The extension's own suites use a stand-in for Cerea.
- **#798:** 56 of 56 text notes kept their full text, 28 of them on a slowed processor, with the save request simulated. In the pull request, the PDF browser tests passed 29 of 29 on a fresh build.

## The release itself

Another Claude session ran the release. As it reported:

- `release.sh` printed `released v0.96.0` for `7619e0e71`, with CI and the kit workflow green on that commit.
- The fresh-kit sign-in with the published images passed, and so did the upgrade check from 0.50.0.

Checked again afterwards:

- The tag `v0.96.0` and the `stable` branch point at `7619e0e71`, and the [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.96.0) is published.
- The `cerea` and `cerea-documents` images can be read without a login.
- **The desktop builds were not attached** when this was written; [their workflow](https://github.com/paoloviviani/Cerea/actions/runs/51128519387) was still running.

## Not verified

- **Browsers and devices:** Firefox, Safari and Edge, a real phone or stylus, and the extension on Windows and macOS.
- **The extension** with a real model, with GitLab or Entra ID as the provider, and with uploads or downloads. Entra ID may refuse its token requests.
- **PDF editing** of real Acrobat forms.
- **A sub-agent that works for 30 minutes** and outlasts its gateway token, against a real provider.
- **The new place of the notices** (#800) on a built image: it has component tests, and a review measured it at eight window widths with a copy of the box in the running chat.
- **Several chat replicas,** during the update or while a PDF is saved.
- **How fast the database grows** with transcripts in real use.
- **Sign-in through a real GitLab** with this build. The owner signed in through GitLab on a test build of 0.95.1's fix, and that code has not changed since.
- **The desktop app** was not rebuilt or tested by hand; it has no code change.

## Known problems

To be fixed in the next release. The first three are in the release notes.

- An attached PDF opened while the answer is still being written has no Edit button. The button appears when the file is closed and opened again after the answer has finished. On a phone the file closes by itself when the answer ends.
- An approval card can keep live buttons after Stop, if the page was reloaded while it waited, and after Cancel on the debugging bar. Allow then runs nothing. After Cancel, the assistant is told that the page changed.
- In the extension's narrow side panel, an approval card is not scrolled into view: Allow and Deny can be hidden behind the message box until the user scrolls. A bar above it says that a request is waiting.
- Stop does not cancel a page load that has already started in the extension; no later step runs.
- The extension asks the user to check that the sign-in page shows the code. Keycloak's pages did not show one.
- Smaller faults in PDF editing: after a save the notice and the pane can show different version numbers; saves made at the same moment can be refused with "Too many PDFs are being saved right now", with the changes kept; and a new image can land on top of a signature.
- A sub-agent can read 40 pages in all, because its two page-reading tools count 20 each. The owner asked for 20.
- A connector that another part of the answer loads while a sub-agent is paused is not offered to that sub-agent when it resumes. The same in 0.95.1.

## Risks

- **#780 changes the code behind every chat answer.** It has no switch to turn it off.
- **A sub-agent can cost much more than before.** It has no token limit; the gateway's quotas still apply. A message may start ten, three at a time, and their time does not count towards the message's own limit, so a message can run for hours.
- **Transcripts keep tool results** as long as the chat, up to about one million characters each. Secrets are removed by known patterns, which can miss one.
- **Long sub-agent runs and tokens.** Model calls, web search, document extraction and the reviewer ask for a current gateway token. Without the user's background access they keep the first one, which can expire. Image generation, transcription, the document tools and the knowledge file tools always keep the first one.
- **PDF saves handle untrusted files.** The check runs in a separate process limited to 512 MB and 10 seconds, at most two at once. The chat needs that memory beside its own.
- **Two saves of one PDF at the same moment** are put in order inside one chat process only, not across replicas.
- **Mixed versions.** A background task started on 0.96.0 fails when 0.95.x continues it, because 0.95.x reads limits that 0.96.0 no longer stores. This matters with several replicas during an update, and after going back.

## Rollback

From 0.96.0 to 0.95.1 needs no data change. The step was run with an earlier build, without the browser extension and #798. The rest of this paragraph comes from reading the code. Background tasks started on 0.96.0 fail there. Saved PDF versions stay. Browsers connected through the extension stay in the list as offline. 0.95.1 does not know the transcripts: it leaves those of a deleted chat in the database, and the daily clean-up of 0.96.0 removes them after a later update. Going back to 0.94.1 still means restoring the backup taken before 0.95.0.
