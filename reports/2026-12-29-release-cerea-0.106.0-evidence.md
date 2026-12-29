# Release evidence: Cerea 0.106.0 (draft)

- **Date:** started 2026-12-29.
- **Status:** **draft, not released, not tagged.** The version (0.106.0, a minor one: it holds new behaviour as well as fixes) and the final list are set when the release PR is made. The owner said on 2026-12-29 "Yes, don't wait for me" to releasing Cerea and then the Mac app once the last two PRs are merged and the tests pass. No upgrade of the live stack is part of it.
- **Gateway:** Pystino 0.51.2, unchanged; no Pystino release is needed.

## What is in it

| PR | Summary |
|---|---|
| [#966](https://github.com/paoloviviani/Cerea/pull/966) | Vibe: the models of the user's own plan and providers, as opencode has them. |
| [#967](https://github.com/paoloviviani/Cerea/pull/967) | Computers page: the workspace menu, with Archive. |
| [#968](https://github.com/paoloviviani/Cerea/pull/968) | Question and approval cards close with their reply; a reply no longer goes on without waiting for the user's answer; questions and approvals go with their chat. |
| [#970](https://github.com/paoloviviani/Cerea/pull/970) | A chat drops the agent sessions of removed computers. |
| [#971](https://github.com/paoloviviani/Cerea/pull/971) | On Auto, harmless listings and everyday read-only commands skip the reviewer (open when this was written). |
| [#972](https://github.com/paoloviviani/Cerea/pull/972) | A chat is picked up about 2 seconds after its agent session ends (open when this was written). |
| [#973](https://github.com/paoloviviani/Cerea/pull/973) (server side only) | A computer's default profile also applies to the sessions a chat starts there, unless the model chooses otherwise (when told to). The owner added this to the release on 2026-12-29. |

## Tests planned on the final main, with Nano, on a fresh stack

- **#971:** a live Auto session running the owner's command (a listing of files above the project, `2>/dev/null; echo "exit: $?"`) and `ls *.md`, with no card and no reviewer.
- **#972:** a chat that starts a session on a computer with a real model, and the time until the chat hears it ended.
- **#970:** removing a computer that has sessions listed in a chat.
- **#968:** a question card with a real model.
- **Default profile for chat-started sessions:** a chat starts a session on a computer that has a default profile, once without naming a model and once asking for another one; and one more case: a computer whose default profile is a model that does not come from the gateway (**not verified** if it cannot be run).
- **#966:** needs the owner's own Mistral sign-in: **not verified** unless it can be tried.
- The usual checks: upgrade from 0.105.0 and back, the sign-in exchange with the built image, and the release script's fresh-kit test and upgrade check from the oldest supported release.

## Results

Not run yet.

## Known conditions of the test model

The model server for Nano may stop every reply at 4,096 tokens, reasoning included, when a request sends no limit, and report a cut tool call as finished (found by reading the code; being confirmed). If a long answer or a large tool call fails in the round, that is checked first, and noted here.

## Not verified

To be filled in with the results (a real Mistral account, a Mac, Safari, and any Mac job without a runner).
