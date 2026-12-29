# Release evidence: Cerea 0.105.0

- **Date:** started 2026-12-29.
- **Status:** **released** 2026-12-29 on the owner's go ("release after this new batch, including the desktop app", 2026-12-28): tag `v0.105.0` on `0807fd58`, the merge of [#964](https://github.com/paoloviviani/Cerea/pull/964); `stable` moved. The release script's fresh-kit test printed `E2E_OK` and its upgrade check printed `UPGRADE_OK v0.50.0 -> v0.105.0`, with the re-key done. The route from the build machine to the model server was unchanged in every sample while they ran. `macos (arm64)` on #964 was cancelled for lack of a runner: **not run**. The Electron preview builds and the Mac app patch release follow separately. The live stack was not touched.
- **Tested commits:** the head of [#954](https://github.com/paoloviviani/Cerea/pull/954) (`448382b8`), which holds the whole batch in one branch on top of main `cedcf18c`, built into an image and a galopin binary on a scratch stack with Nano as the model. #954's own CI was still running when these tests were done. The fix [#963](https://github.com/paoloviviani/Cerea/pull/963) (`970555e3`) was tested on its own head, below. The release commit will be tested again where its content differs.
- **Gateway:** Pystino 0.51.2 (no change since).

## What is in it

| PR | Summary |
|---|---|
| [#951](https://github.com/paoloviviani/Cerea/pull/951) | `galopin launch vibe` lists the models of the user's own Mistral plan; tool commands are no longer replaced. |
| [#952](https://github.com/paoloviviani/Cerea/pull/952) | Says that galopin comes with the Cerea app when it is older there. |
| [#953](https://github.com/paoloviviani/Cerea/pull/953), [#957](https://github.com/paoloviviani/Cerea/pull/957) | Vibe and goose commands, and calls without a command, show their arguments on approval cards. |
| [#956](https://github.com/paoloviviani/Cerea/pull/956) | The files a Vibe agent shows, and a session's files listed on the web (Artifacts). |
| [#960](https://github.com/paoloviviani/Cerea/pull/960) | A model's Max input tokens counts as its context limit. |
| [#954](https://github.com/paoloviviani/Cerea/pull/954) | The branch that carries the rest: [#958](https://github.com/paoloviviani/Cerea/pull/958) (a computer paired from the user's own Cerea needs no Confirm), [#959](https://github.com/paoloviviani/Cerea/pull/959) (Vibe on the user's own Mistral plan without a system keyring; own models only with a sign-in), [#961](https://github.com/paoloviviani/Cerea/pull/961) (100 scheduled chats at once instead of 4), [#962](https://github.com/paoloviviani/Cerea/pull/962) (models look at pictures that tools return), and its own change: a computer's agent folders can always be browsed and edited. |

## Tests on #954's head, with Nano

| Case | Result |
|---|---|
| **Upgrade from v0.104.0 to the candidate and back** (`upgrade-check.sh` with a go-back step added to a throwaway copy) | **Pass.** `UPGRADE_OK` and `BACK_OK` (393 s): a chat with an attachment, a knowledge base with a file and a project with a chat were intact after the upgrade and again after going back; the person-key re-key ended `done` with nothing left over. The route from the build machine to the model server was unchanged in every sample. |
| **Sign-in exchange with the built image against the live sign-in provider** (a made-up code with the real state and cookies, from a scratch container with its own database) | **Pass.** Status 400 (client accepted, code refused), not the 401 `invalid_client` of 0.95.0. A real user's sign-in was not tried. |
| **Pairing without the click** | **Pass.** A hand-typed `galopin enroll` for a computer with coding agents stayed `pending` (galopin said to confirm it in the code panel). With the one-time code from Pair a computer the computer arrived paired with no click. galopin's text says the code works if it starts within 10 minutes while the code itself lives 15 minutes. |
| **A photo in a shared folder, no tool named** | **Pass.** Nano listed the folder, read the image and described rolled injera correctly (the picture showed that). |
| **A model with only Max input tokens set (1,000,000) and no context window, in a Vibe session** | **Pass.** The context panel shows 16,375 / 256,000 tokens. |
| **Vibe and goose sessions, with galopin built from the head: cards for a command, a page fetch and an MCP tool** | **Pass for the cards.** Each engine raised an approval card, with the command or the arguments, for a shell command, a page fetch (goose loaded a skill and ran `curl`, each with a card), and a connector list and call. The answers for the command (its printed text) and the page (its title) were right. |

## A fault found by these tests, and its fix

- **Fault:** a file an agent shows (galopin's `show_user`) was not drawn as a card, and did not appear under Artifacts, when it opens as code or text, slides, Mermaid or React; HTML files worked. It happens on every engine and dates from Cerea 0.95.0, so **0.95.0 to 0.104.0 have it**. Only the web page was wrong; galopin was not. The first test, on #954's head, showed it on Vibe and goose (the shown-file record was in the transcript, but the web kept a plain tool row and "Nothing shown yet").
- **Fix:** [#963](https://github.com/paoloviviani/Cerea/pull/963) (`970555e3`, #954's head plus the fix). It is part of this release. #954 is on main; #963 must be on main too, with the content tested, before the tag.

## Tests on #963's head (`970555e3`), with Nano, on a fresh stack

| Case | Result |
|---|---|
| **The shown-file card on Vibe, goose and opencode** (a text file `notes.txt`, an HTML page and a Mermaid `flow.mmd`, each made and shown by the agent) | **Pass.** On all three engines: a card for each file in the conversation, a row for each under Artifacts, both still there after a page reload, and clicking the HTML card shows the page in the panel. Not tried: a Markdown file as slides; the content of the `notes.txt` card after a click. goose asks for approval on `show_user` (known; goes to the backlog). |
| **An MCP tool through a connector switched on in the browser** (Resources, Connectors for agents, per computer) | **Pass on Vibe and goose.** Cards for the connector list, the call and the connector's own "Agent action", and both agents returned the word the test connector gives (`birch`; the connector logged the calls). One Vibe session started right after the switch did not see the connector; a new session about a minute later did, which suggests a short delay before a computer learns of a switch (seen once, not investigated). The switch is the user's list under Resources, not a per-session setting: a session can only narrow it. |

## Known observations (not investigated, not blocking)

- **A connector switched on just before a session starts may not be visible to it.** Seen once on Vibe: a session started right after the switch under Resources, Connectors for agents did not see the connector; a new session about a minute later did. It points to a short delay before a computer learns of the switch; this was not looked into.
- **goose asks for approval on `show_user`** (known; backlog).
- **galopin's text says a pairing code works if galopin starts within 10 minutes; the code itself lives 15.**

## Not verified

- A real Mistral account, a real Mac, Safari, a Markdown file shown as slides. The Mac arm64 desktop build of #956 was not run (no runner). #954's CI was not finished when these tests ran.
- The release script's fresh-kit test and its upgrade check from the oldest supported release; they run at release, before `stable` moves.

## Risks

- A computer needs the new galopin for most of this batch. The owner's rule: every Cerea release is followed by a patch release of the Mac app with that Cerea's galopin inside.
