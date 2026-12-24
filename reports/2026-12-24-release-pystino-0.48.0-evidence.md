# Release evidence: Pystino 0.48.0

- **Date:** 2026-12-24. Written before the tag; "The release itself" was added afterwards.
- **Status:** released on 2026-12-24.
- **Tested commit:** main `bcf53475`, on a built image. The release pull request, [#147](https://github.com/paoloviviani/Pystino/pull/147) (`a769a5c17`), adds the version, the pins of the deploy files and the notes, and no other code.
- **Owner go:** 2026-12-24, 16:20 UTC: "Don't wait for me, keep pushing", in answer to the plan to publish both releases once the final test passes; and 17:45 UTC: "publish without the nano test". The upgrade of the live stack is not part of it.
- **Paired with** Cerea 0.97.0 in its own deploy files. Cerea 0.98.0 pins this release; see [its evidence](2026-12-24-release-cerea-0.98.0-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| #141 | Text to speech: `/v1/audio/speech`, voices, prices per million characters, and a console screen. Migration `0101`. |
| #142 | Mistral Vibe sessions stay on one target of a routed alias. |
| #143 | A pinned session leaves a target whose quota is used up. Quota refusals are no longer mailed as hidden errors. |
| #145 | The opencode setup script installs 2.5.1, as Cerea does. |
| #144 | Documentation. |
| #146 | Going back to 0.47.0 after speech was used, and empty speech settings. |

## Verified

- **Upgrade from the published 0.47.0, back to it, and forward again,** on the same data, with Cerea. Each start of the stack took 13 to 34 seconds. Stored sign-ins kept working, chat and console sign-in passed each time, and no table lost rows.
- **Going back with a speech model,** on the built image: the downgrade refuses, changes nothing and names what is left; the gateway starts again; after the model is deleted, the downgrade and a new upgrade work. The published 0.47.0 was started after a downgrade without speech data.
- **Quotas on a routed alias:** 48 combinations of rules and quotas, which 0.47.0 fails. No mail is sent for quota refusals.
- **The real Mistral Vibe 3.1.3:** six sessions of four turns each stayed on one target, and moved after a 503 or a used-up quota.
- **The opencode setup script** on Linux: a fresh install, a second run, an update from 1.19.3 that keeps settings and sessions, and `--key-in-env`.
- **Speech** with a stand-in provider: prices, quotas, limits, failures, privacy and grants.
- **40 and 80 streams at once.**
- **Sign-in to the console** with Keycloak on another address.
- **CI** on #147: the gateway job and the check that the pins agree passed. Its console job was skipped, because #147 changes nothing in the console.
- **Independent reviews** of #146 and #147: nothing that blocks.

## Not verified

- **A real model on this commit.** Mistral 5 Nano ran on an earlier main; the run on the final code was not done, because the model was not running. The owner chose to publish without it.
- Speech with a real provider or a real Kokoro, and its timeout.
- The upgrade of Pystino on its own, without Cerea.
- The setup script on macOS.
- The upgrade on a large database.

## Known problems

- On a `weighted` alias, a request drawn to a target whose quota is used up is refused. This is documented.
- Vibe crashed once at its start, and opencode 1.19.3 hung once. Neither came back.

## Going back

Delete speech models and Kokoro providers, then run the downgrade step in the changelog, then start 0.47.0. Prices per million characters are lost.

## The release itself

Another Claude session ran the release. As it reported, `main`'s CI was green before the tag, the image and stack runs on the tag passed, and the gateway and redaction images can be read without a login.

Checked here: the tag `v0.48.0` points at `a1e2b8bc`, the merge of #147, and Cerea's contract check passed against the published gateway image. The [GitHub release](https://github.com/paoloviviani/Pystino/releases/tag/v0.48.0) is published.
