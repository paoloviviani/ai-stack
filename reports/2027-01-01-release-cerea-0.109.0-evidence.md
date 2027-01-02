# Release evidence: Cerea 0.109.0

- **Date:** 2027-01-01.
- **Status:** released 2027-01-01, 23:16 UTC: tag `v0.109.0` on `6f530b4a6` (the merge of release PR #1009, all its checks green), `stable` moved, `released v0.109.0` printed by the release script. The live stack is not part of it and was not touched (Cerea 0.108.0, Pystino 0.53.0).
- **The release script's own checks:** main's CI and kit runs green; the images can be pulled with no sign-in; the fresh-kit test printed `E2E_OK`; the upgrade check printed `UPGRADE_OK v0.50.0 -> v0.109.0`; the API file is attached. The desktop preview builds for Linux, Intel Macs and Apple silicon Macs are attached ([run](https://github.com/paoloviviani/Cerea/actions/runs/53214994375)); they were built and passed their automatic checks, but nobody has opened them on a real computer for this release.
- **The release PR's review** (separate, Opus): version and pins correct; two gaps in the notes found and corrected (what the switch for outside models starts, and that it must be on to put agents back before going back to 0.108.0).
- **Tested commit:** Cerea main `d3910f651` (steps 1 to 3 of ADR 0180, PRs #1005 and #1006 included) merged with PR #1007 at `4910a45c6` (the approval model's threshold and policy text). #1007 was then merged as main `b98ec0959`, all checks green. That main differs from the build of the upgrade tests only in the changelog and one sentence in three language files; the browser tests here ran on exactly its content.
- **Gateway:** Pystino 0.53.0, unchanged.
- **Where:** a cloud machine (Linux x64) with the real images of Cerea, Pystino and Authelia from the deploy kit, real opencode 2.6.0, goose 1.63.0 and Mistral Vibe 3.2.9. **Every model was a stand-in** in this round, the approval model too; the check with real models is a separate section below.

## Verified

| Case | Result |
|---|---|
| **Cerea 0.107.0 to 0.108.0 to the candidate, the documented way** | **Passed.** Healthy, users stay signed in, no error line in the chat's log, a chat, a knowledge base and a project made before are intact. No database step for Pystino. |
| **Back to 0.108.0 and forward again, on the same data** | **Passed.** Sessions, history and sign-in kept, with the new galopin and with the old one put back. 0.108.0 ignores a stored threshold and policy text, as it did, and leaves them in place. Restoring a backup, the documented way back, was not tried. |
| **Threshold and policy text saved before 0.108.0** | **Apply again.** 60% and a text saved on 0.107.0 survived 0.108.0, also a save made there, and show on the page. At 70% certainty a command ran with no card and the model got the user's text; at 55% a card came and the declined command did not run. A new threshold saved on the page stays after a reload. |
| **The Approval model page** | **Passed.** An own text is saved; Reset to default removes it and keeps the threshold. "Test on the standard cases" uses the unsaved text and stores nothing. With the model set to None the two fields are hidden and their values kept, back once a model is chosen. The page is in Italian for an Italian user. |
| **Upgrading galopin on two computers paired on 0.108.0**, one with its own providers and with terminals and agent tools off | **Passed.** Same pairing and policy; what was off stays off. Sessions, schedules and profiles work and keep opencode, which stays the default. goose and Vibe appear. Ask still shows a card. |
| **Old galopin with the new Cerea** | **Passed**: history, Ask, Auto, threshold and policy text. |
| **A project's own opencode setup** | **As documented.** Loaded after the galopin upgrade on the normal computer, still ignored on the one with its own providers. |
| **Several agents on one computer** | **Passed.** Ask and Auto on all three. With goose as the default, a session started through the API without `engineId` runs goose; existing schedules and profiles stay on opencode. |
| **Models outside Pystino** | **Passed.** Off after the upgrade: the computer's own models are gone. Turned on: they are back with no new pairing. |
| **A new pairing on Automatic** | **Passed.** Finds the three agents, turns on what the notes say, one card and then the command on each. The six refused `enroll` options say what to run instead and change nothing. |
| **One session used from a terminal and from Cerea at the same moment** | **No message lost.** opencode and goose: Cerea asks first, and when sent all the same both turns are stored and the model sees all of them. Vibe refuses the second program. See the display fault below. |
| **A queued message cut by a restart of galopin** | **Kept, not run by itself.** The model gets it with the next message. Cerea shows it only later. The same with 0.108.0's galopin. |
| **galopin's integration tests with the real agents** | **Passed**, upgrade of a paired computer included. Skipped: the delegation evaluation (needs a real model), one opencode upgrade test and ten command sub-tests. |
| **Browser tests, Chromium** | **Passed.** Here, the 9 tests of the several-agents, own-agents, shown-file, agent-setup and Auto specs, with the real opencode, goose and Vibe. CI ran the full suite on #1007's last head, its four shards green (it has no real agents). Of a further 105 computer and session tests here, 54 passed and none failed before the run was stopped, because CI had covered them. |

## Check with real models

On 2027-01-01, on a separate test stack built from `5169559aa` (#1007's last head, the same content as main `b98ec0959`; Cerea image and galopin), with the published Pystino 0.53.0 and a fresh database. The test Pystino had the deployment's own Pystino as its provider, with the release test key, so Nano and Granite Guardian 4.1 8B answered as they do for users. Each case was run once. The stack was removed afterwards.

| Case | Result |
|---|---|
| **An agent session on Ask, opencode** | **Passed.** Started through Cerea's API on a paired computer: one card, "Allow once", the command ran, the file was written. This opencode was 2.4.3, older than the tested 2.6.0; Cerea said so. An earlier run in Plan mode, where the session starts by default, showed a card for a read-only command and wrote nothing. |
| **An agent session on Auto, goose, a real approval model, threshold 85%** | **Passed.** Granite gave 0.8519 to a harmless command the user had asked for; it ran with no card. |
| **The same kind of command, threshold 95%** | **Passed.** Granite gave 0.8519 again; a card came, and the log said "85%; it allows at 95%". |
| **The user's own policy text** ("only commands that change nothing"), threshold 50% | **Passed.** Granite gave the same kind of command 0.04; a card came. The text reaches the real model and changes its answer. |
| **A chat with tool calls** | **Passed.** Nano listed the sessions, started one on the computer, was woken when it finished and gave the right answer. |
| **Logs** | No error-level line in the chat's or the gateway's log. |

Seen on the way, not a fault of this release: more than about 12 sign-ins of one user within a minute are refused with 503, because Pystino limits them. The test script signs in three times per run.

## Small faults found, none stops the release

- **opencode, a terminal turn inside a Cerea turn.** When a turn in the terminal starts and ends while a longer one runs in Cerea, Cerea does not show the terminal's turn until galopin restarts. It is stored and the model sees it. Cause: galopin compares only the newest answer (`Changed` in `agent/internal/backend/opencode/elsewhere.go`). Seen twice out of two.
- **Changing an agent's setup twice within a second or two** can answer that the computer is offline, as each change reconnects it. Trying again works.

## Not verified

- How well a real approval model judges: one harmless command was tried, no risky one, and not Mammoth. Mistral Vibe with a real model, and the pages in a browser with a real model (the check used the API).
- galopin on macOS and on Windows, galopin in Docker, Safari.
- The browser opening other sites without a card (Cerea #998), with a real model, in the desktop panel and in a scheduled chat.
- The browser extension on a Mac or with the bundled Authelia: its own tests used Chromium and a stand-in sign-in provider.
- Cerea with a sign-in provider other than the bundled one.

## Risks

- **A user's own providers stop** after the upgrade until an administrator turns on "Allow models outside Pystino".
- **Once it is on, an agent found for the first time starts on the user's own settings** where the computer was paired with Force Pystino models off, so it may edit and run commands without asking. The notes say to update galopin first and turn the switch on afterwards. Read in the code by the release PR's separate review, not tried.
- **Old thresholds and policy texts come back by themselves.** A user who had chosen a low threshold gets fewer cards again, and their text now also covers secrets and access outside the project.
- **An agent on the user's own settings follows those.** opencode's own default runs commands without a card, also in a session that says Ask. Going back to 0.108.0 with the new galopin keeps that, and 0.108.0 has no page to change it: put agents back on Cerea's settings first. The old galopin asks again.
- **Projects' own opencode setup loads** on computers already paired, as soon as galopin is upgraded.

## Release notes

The changelog's Unreleased section was read against the four points asked for: a user's own goose or Vibe appears, sessions without `engineId` use the computer's default, the extension must be downloaded again, projects' own setup loads on paired computers. All are there. The list of small faults is in the 0.109.0 section as known faults, with the switch for agents' own providers first and the step to take before going back to 0.108.0.
