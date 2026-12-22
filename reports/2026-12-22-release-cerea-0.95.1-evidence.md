# Release evidence: Cerea 0.95.1

- **Date:** 2026-12-22. One fix on top of 0.95.0, in Cerea PR [#791](https://github.com/paoloviviani/Cerea/pull/791).
- **Owner go:** 2026-12-22, 11:47 UTC: "yes" to releasing 0.95.1 and putting it on the live stack as soon as it is reviewed and tested.
- **Pins:** Pystino 0.46.0, unchanged. Galopin did not change.

## Why

With 0.95.0, chat sign-in through GitLab ends in HTTP 500. It was found on the live stack right after its upgrade, and it affected everyone who signed in to the chat.

openid-client 6 escapes `- _ . ! ~ * ' ( )` in the client id and secret of the `Authorization: Basic` header. The OAuth standard (RFC 6749) asks for URL-encoding, so a provider that decodes the header reads the right value. GitLab compares it as it arrives and answers `invalid_client`. Token refresh sends the same header.

The [evidence of 0.95.0](2026-12-22-release-cerea-0.95.0-evidence.md) named this under "Not verified", for a client id with punctuation. It was not tested or raised with the owner before the release. The release tests used Keycloak, which decodes.

## What is in it

The credentials are encoded as openid-client 5 did up to 0.94.1: those characters stay as they are. Sign-in, token refresh and token revocation share the one function. There is no new setting. The rest of the pull request is tests and the release commit: versions, kit pins and changelog.

## Verified

On an image built from `ac460303e`. The head of the pull request, `aa9794a1e`, differs from it by one line in a test file.

The test provider is Keycloak 26.4 behind a small proxy that compares the Basic credentials without decoding them, as GitLab does. The client id contains `-` and `.`, the secret `-`, `~` and `!`.

| Image | Provider | Result |
|---|---|---|
| 0.95.0 app code (`3c3ac45`, same `src/` as the release) | does not decode | Chat sign-in ends in HTTP 500. The provider received escaped credentials and refused them. |
| 0.95.1 | does not decode | Chat sign-in, two token refreshes and sign-out work. Console sign-in works too, but it sends no Basic header. |
| 0.95.1 | plain Keycloak, which decodes | Chat and console sign-in, token refresh and sign-out work. |

- **Tests in the code:** sign-in, refresh and revocation against a provider that does not decode. 5 of the 23 tests in that file fail with the code of 0.95.0, and all pass with the fix.
- **Review:** two independent reviews found nothing wrong in the fix. Both found the same mistake in a test (two arguments swapped, which failed the type check); it is corrected.

## The release itself

Another Claude session ran the release and reported it done. Checked again afterwards:

- The tag `v0.95.1` and the `stable` branch point at `4f59f65a4`, and the [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.95.1) is published.
- [The `ci` run on that commit](https://github.com/paoloviviani/Cerea/actions/runs/51058300239) passed, with the short end-to-end suite. The full one passed on the pull request. The `cerea` image can be pulled without a login.
- **The desktop builds were not attached** when this was written: the Linux and Apple silicon builds had passed, and the workflow was still waiting for a macOS runner for the Intel build.

With a real GitLab, as reported and not repeated here:

- Before the release, the owner signed in and chatted on a test build of the same fix.
- After it, that session saw GitLab accept the credentials that the published image sends.

## Not verified

- **An underscore in the secret**, on the built image. The unit tests cover it.
- **Token revocation** on the built image; unit tests only.
- **Authelia** and other providers were not tried again.
- **The upgrade from 0.95.0 or 0.94.1** was not repeated by hand. The release script runs its own upgrade check, from 0.50.0. Nothing that touches the database changed.

## Risks

- **A provider that does not decode** still refuses a client id or secret with other special characters, such as `%`, `+`, `/`, `:` or a space. That was already so in 0.94.1.
- **Going back:** from 0.95.1 to 0.95.0 needs no data change, but chat sign-in through GitLab breaks again. Going back to 0.94.1 means restoring the backup taken before 0.95.0.
