# Draft release evidence: the Pystino release after 0.47.0

- **Status:** draft, written 2026-12-24. No version, no tag and no owner go yet.
- **Tested commits:** main `663fea13`, and main `bcf5347` (with [#146](https://github.com/paoloviviani/Pystino/pull/146)) for going back.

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

- **Back to the published 0.47.0 and forward again,** on the same data, with Cerea.
- **Going back with a speech model,** on the built image: the downgrade refuses, changes nothing and names what is left; the gateway starts again; after the model is deleted, the downgrade and a new upgrade work. The published 0.47.0 was started after a downgrade without speech data.
- **Quotas on a routed alias:** 48 combinations of rules and quotas, which 0.47.0 fails. No mail is sent for quota refusals.
- **The real Mistral Vibe 3.1.3:** six sessions of four turns each stayed on one target, and moved after a 503 or a used-up quota.
- **The opencode setup script** on Linux: a fresh install, a second run, an update from 1.19.3 that keeps settings and sessions, and `--key-in-env`.
- **Speech** with a stand-in provider: prices, quotas, limits, failures, privacy and grants.
- **40 and 80 streams at once.**
- **CI and an independent review** of #146.

## Not verified

- Speech with a real provider or a real Kokoro, and its timeout.
- The setup script on macOS.
- The upgrade on a large database.

## Known problems

- On a `weighted` alias, a request drawn to a target whose quota is used up is refused. This is documented.
- Vibe crashed once at its start, and opencode 1.19.3 hung once. Neither came back.

## Going back

Delete speech models and Kokoro providers, then run the downgrade step in the changelog, then start 0.47.0. Prices per million characters are lost.
