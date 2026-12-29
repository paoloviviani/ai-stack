# Release evidence: Cerea 0.106.0

- **Date:** started 2026-12-29.
- **Status:** released: tag `v0.106.0` on `471de1e3f`, `released v0.106.0` printed 2026-12-29 (the release script's fresh-kit test printed `E2E_OK`, its upgrade check from v0.50.0 printed `UPGRADE_OK`, desktop builds attached). The live stack was not touched.
- **Tested commit:** `280715d48` on main. The version (0.106.0, a minor one: it holds new behaviour as well as fixes) and the final list are set when the release PR is made. The owner said on 2026-12-29 "Yes, don't wait for me" to releasing Cerea and then the Mac app once the last two PRs are merged and the tests pass. No upgrade of the live stack is part of it.
- **Gateway:** Pystino 0.51.2, unchanged; no Pystino release is needed.

## What is in it

| PR | Summary |
|---|---|
| [#966](https://github.com/paoloviviani/Cerea/pull/966) | Vibe: the models of the user's own plan and providers, as opencode has them. |
| [#967](https://github.com/paoloviviani/Cerea/pull/967) | Computers page: the workspace menu, with Archive. |
| [#968](https://github.com/paoloviviani/Cerea/pull/968) | Question and approval cards close with their reply; a reply no longer goes on without waiting for the user's answer; questions and approvals go with their chat. |
| [#970](https://github.com/paoloviviani/Cerea/pull/970) | A chat drops the agent sessions of removed computers. |
| [#971](https://github.com/paoloviviani/Cerea/pull/971) | On Auto, harmless listings and everyday read-only commands skip the reviewer. |
| [#972](https://github.com/paoloviviani/Cerea/pull/972) | A chat is picked up about 2 seconds after its agent session ends. |
| [#973](https://github.com/paoloviviani/Cerea/pull/973) (server side only) | A computer's default profile also applies to the sessions a chat starts there, unless the model chooses otherwise (when told to). The owner added this to the release on 2026-12-29. |

## Test round (main 280715d4, fresh scratch stack, Nano as the model)

Setup: Cerea image and galopin built from the commit; the published gateway 0.51.2, documents and redaction images; the homelab preset with the bundled sign-in; fixed network ranges; the production Nano model reached through a test provider, with two public model names. Computers were galopin from the same commit, each with its own home: one on opencode 2.6.0, one on Mistral Vibe 3.2.9 (the installed copy, used read-only). Everything below was run by hand through the chat's own API, and the browser parts with a headless browser. Nano had been patched on the model host that day (no 4,096-token cut) and its load test was over.

To make Auto's reviewer work on a bare stack, the administrator switch for the reviewer was turned on and a stand-in "decision" model (the same Nano) was added to the gateway, because the reviewer would not switch on without one. In the #971 cases no probability was recorded (see below), so the stand-in only satisfied the setup.

| Case | Result |
|---|---|
| **#971, opencode, Auto** | **Passed.** `ls .. 2>/dev/null; echo "exit: $?"` and `ls *.md` ran at once. No card. The reviewer's log says "read-only" for both ("a listing of names outside the workspace", "a plain read inside the workspace"), applied, no probability recorded (the review was settled without the model). The output was shown in the reply. Before the reviewer was switched on, the same two commands showed a card on Auto; that is the existing behaviour with the reviewer off, not a fault. |
| **#971, Vibe, Auto** | **Passed**, same two commands, same log entries, no card. |
| **#972** | **Passed.** A chat with Nano started a session on a computer; the session went idle at 18:48:55.684; the chat's new message was created at 18:48:57.755, 2.07 seconds later; the chat then read the result and printed it correctly (the files named in the command). One run. Not run: several sessions ending together, a stop (up to 15 seconds), a reply in progress. |
| **#970** | **Passed.** A computer with five sessions, four of them listed in the sidebar (three "release test", one "card probe"), next to a chat that had started one: after `DELETE /api/v3/computers` (204), its rows left the sidebar, the chat's own text and card stayed, no "Computer removed" row appeared, and `GET /api/v3/computers?include=agents` listed the computer's id under `removedIds`. |
| **#968, reply stopped with a question open** | **Passed** (a chat with Nano). The model asked a question with the question tool; the reply was stopped while the question was open; the page then, and after a reload, showed no question text and no Send or Skip buttons, "Cancelled with the reply" in the reply, and an empty, usable message box. Not run: a failed reply, a restart, an answer sent too late, the two-asks-at-once case, deleting a chat with open asks (these are covered by the PR's own tests). |
| **Default profile, chat-started session, no model named** (opencode and Vibe) | **Passed.** With a default profile naming the second model, the session ran on that model on both engines (on opencode the engine's own default is the other model; Vibe's own default was not recorded). |
| **Default profile, model asked for** (opencode) | **Passed.** Asking for the other model in the chat started the session on that model. |
| **Default profile that is a model the computer does not offer** | **Not run.** The profiles page refuses to save a profile whose model the computer does not list (400), so the state cannot be made by hand. The chat's refusal text for it was not seen. |
| **Vibe or goose does not take the chosen model (prompt not sent, chat says so)** | **Not run.** No model was found that Vibe lists but refuses. goose was not installed for this round. |
| **A default profile with a model not from the gateway** (the user's own plan or provider) | **Not run.** Needs a real Mistral sign-in. |
| **#966** | **Not run.** Needs the owner's own Mistral sign-in. |
| **Sign-in exchange with the built image** | **Passed.** The callback of the real sign-in provider's settings answered 400 and the log recorded the provider's challenge; the check's pass criterion is a 400, not a 401. |
| **First sign-in on the scratch stack (the fresh-kit sign-in script, by hand)** | **Passed**: the chat page and the code page answered 200 and it printed `E2E_OK`. The release script runs its own fresh-kit test again at release time. |
| **Chat logs** | No error-level line in the chat's log over the whole round. |
| **Route to the model server on the host** | Checked during the round: unchanged. |

Not run on purpose: upgrade from 0.105.0 to the candidate and back as a separate test. The release script's own fresh-kit test and upgrade check run at release time and are recorded below when it has run.

## Known conditions of the test model

Before the round, Nano was patched so that replies without a limit no longer stop at 4,096 tokens and a cut tool call reports a length stop. No reply in the round failed or ran on; no case was affected by the earlier limit.

## Not verified

- A real Mistral account (#966; the Vibe own-models parts of #973), a Mac, Safari: not available here.
- The Intel Mac job of #971 and both Mac desktop builds of #973 were cancelled for lack of runners in their own CI. The release PR's CI ran them: the Linux, macOS (x64 and arm64) desktop builds and the macOS smoke test passed (the smoke job had been cancelled once for lack of a runner and passed on a re-run). All other checks of the release PR passed.
- The default profile cases listed as not run above.
- goose in this round.
- The reviewer with a model: the #971 cases never reach it; whether a real decision model answers a command that is not a plain read was not run here.

## Risks

- A computer that was not updated keeps the old behaviour of #971 (galopin and Cerea both changed); the changelog says so.
- #973 changes which model a chat-started session uses on a computer with a default profile: users with one will see the profile's model instead of the engine's default.
- The stand-in decision model and the reviewer's switch were setup, so the reviewer's real behaviour with a model was not exercised.
