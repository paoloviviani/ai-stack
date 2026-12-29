# Release evidence: Cerea, the batch after 0.104.0 (draft)

- **Date:** started 2026-12-29.
- **Status:** **draft, not released, not tagged.** The version number (0.105.0 by the usual numbering) and the final list are set when the release PR is made. The owner said on 2026-12-28 "release after this new batch, including the desktop app". No upgrade of the live stack is part of it.
- **Tested commit:** the head of [#954](https://github.com/paoloviviani/Cerea/pull/954) (`448382b8`), which holds the whole batch in one branch on top of main `cedcf18c`, built into an image and a galopin binary on a scratch stack with Nano as the model. #954's own CI was still running when these tests were done. The release commit will be tested again where its content differs.
- **Gateway:** Pystino 0.51.2 (no change since).

## What is in it

| PR | Summary |
|---|---|
| [#951](https://github.com/paoloviviani/Cerea/pull/951) | `galopin launch vibe` lists the models of the user's own Mistral plan; tool commands are no longer replaced. |
| [#952](https://github.com/paoloviviani/Cerea/pull/952) | Says that galopin comes with the Cerea app when it is older there. |
| [#953](https://github.com/paoloviviani/Cerea/pull/953), [#957](https://github.com/paoloviviani/Cerea/pull/957) | Vibe and goose commands, and calls without a command, show their arguments on approval cards. |
| [#956](https://github.com/paoloviviani/Cerea/pull/956) | The files a Vibe agent shows, and a session's files listed on the web (Artifacts). |
| [#960](https://github.com/paoloviviani/Cerea/pull/960) | A model's Max input tokens counts as its context limit. |
| [#954](https://github.com/paoloviviani/Cerea/pull/954) | The branch that carries the rest: [#958](https://github.com/paoloviviani/Cerea/pull/958) (a computer paired from the user's own Cerea needs no Confirm), [#959](https://github.com/paoloviviani/Cerea/pull/959) (Vibe on the user's own Mistral plan without a system keyring; own models only with a sign-in), [#961](https://github.com/paoloviviani/Cerea/pull/961) (100 scheduled chats at once instead of 4), [#962](https://github.com/paoloviviani/Cerea/pull/962) (models look at pictures that tools return), and the change of the title of the branch itself. |

## Tests on #954's head, with Nano

| Case | Result |
|---|---|
| **Upgrade from v0.104.0 to the candidate and back** (`upgrade-check.sh` with a go-back step added to a throwaway copy) | **Pass.** `UPGRADE_OK` and `BACK_OK` (393 s): a chat with an attachment, a knowledge base with a file and a project with a chat were intact after the upgrade and again after going back; the person-key re-key ended `done` with nothing left over. The route from the build machine to the model server was unchanged in every sample. |
| **Sign-in exchange with the built image against the live sign-in provider** (a made-up code with the real state and cookies, from a scratch container with its own database) | **Pass.** Status 400 (client accepted, code refused), not the 401 `invalid_client` of 0.95.0. A real user's sign-in was not tried. |
| **Pairing without the click** | **Pass.** A hand-typed `galopin enroll` for a computer with coding agents stayed pending and asked for the confirmation. With the one-time code from Pair a computer the computer arrived paired with no click. galopin's text says the code works if it starts within 10 minutes while the code itself lives 15 minutes. |
| **A photo in a shared folder, no tool named** | **Pass.** Nano listed the folder, read the image and described rolled injera correctly. |
| **A model with only Max input tokens set (1,000,000) and no context window, in a Vibe session** | **Pass.** The context panel shows 16,375 / 256,000 tokens. |
| **Vibe and goose sessions, with galopin built from the head: cards for a command, a page fetch and an MCP tool** | **Pass for the cards.** Each engine raised a card with the right title and arguments for a shell command, a page fetch (goose ran `curl` and loaded a skill, each with a card) and a connector list and call. The answers for the command and the page were correct. |

## Open

- **A file the agent shows is not drawn as a card.** For both Vibe and goose the `show_user` call succeeds and the transcript's result holds the shown-file record, the computer reports `showUser` and `files` and allows files, but the web page keeps a plain tool row (the raw record when expanded) and the Artifacts tab says "Nothing shown yet", also when the session is opened from the sessions list. The cause is not found; the author of #956 is looking. The test is to be repeated with opencode as the comparison and with a galopin that reports a release version (the build used reported 0.1.0).
- **The MCP call itself did not return.** The agents said no connector was switched on for the session, which is a per-session choice in the web page; the test is to be repeated with it switched on there, as a user would.

## Not verified

- A real Mistral account, a real Mac, Safari. The Mac arm64 desktop build of #956 was not run (no runner). #954's CI was not finished when these tests ran.
- The release script's fresh-kit test and its upgrade check from the oldest supported release; they run at release, before `stable` moves.

## Risks

- A computer needs the new galopin for most of this batch. The owner's rule: every Cerea release is followed by a patch release of the Mac app with that Cerea's galopin inside.
