# Release evidence: Pystino 0.47.0

- **Date:** 2026-12-23. Tested at `cf90d180` on built images. The release commit is `ed030266`, the merge of [#140](https://github.com/paoloviviani/Pystino/pull/140). One more commit of #140 came after the tests; it changes only the changelog and two documentation pages.
- **Owner go:** 2026-12-23, 14:27 UTC: "Yes go ahead with the release", and 14:59 UTC: "Confirmed", to the statement that this is the go to release once the tests pass. The upgrade of the live stack is not part of it.
- **Status:** released on 2026-12-23. Written before the tag; "The release itself" was added afterwards.
- **Paired with:** Cerea 0.96.0, the newest release when it was made. The release commit of Cerea 0.97.0 will pin it.

## What is in it

| PR | Summary |
|---|---|
| [#138](https://github.com/paoloviviani/Pystino/pull/138) | A request gives its database connection back before it waits on a provider. Many simultaneous requests used to block each other and fail with a 500. |
| [#139](https://github.com/paoloviviani/Pystino/pull/139) | The unused identity provider field `subject_claim` is removed (migration 0100). |
| [#137](https://github.com/paoloviviani/Pystino/pull/137) | Fixes to the privacy screens, to audio under redaction, and to deleting and rejecting users where there is no chat. |
| [#136](https://github.com/paoloviviani/Pystino/pull/136) | The documentation, one page per task. |

One database migration, which drops a column. No new setting.

## Verified

- **CI** passed on `a2f997c2`, the last commit of #140.
- **An independent review** of everything since 0.46.1 found nothing that must be fixed before the tag. It ran 182 tests in 9 files and the version, pin and lock checks. Its findings on the changelog and the documentation are fixed in `a2f997c2`.
- **Many requests at once,** against a scripted provider that takes several seconds, on built images:

  | Requests at once | 0.46.1 | 0.47.0 |
  |---|---|---|
  | 60, not streamed | 49 answered, 11 failed with 500 | all answered |
  | 60, streamed | 38 answered, 22 failed | all answered |
  | 120, not streamed / streamed | 56 / 55 answered, the rest failed | all answered |
  | Time | about 37 seconds | 7.5 to 8.5 seconds |

  On 0.47.0, 360 successful requests gave exactly 360 usage rows, and the usage counters rose by the same amount.
- **The paths the change touches:** provider errors, clients that hang up, a quota that runs out in the middle of a burst (40 answered, 80 refused with 429), the privacy pipeline, Valkey stopped, and requests through the proxy.
- **Upgrade from 0.46.1** with data: 13 seconds, of which about 12 without service. The data was identical, and the same API key and console sign-in worked.
- **Going back to 0.46.1** with the two commands in the changelog, run twice, without losing data. Without them 0.46.1 does not start on the new database. Restoring a dump also works, but the usage counters then need **Reconcile** in the console.
- **Deleting and rejecting users** where there is no chat, the switches of the privacy screens, and the console's pages in Chromium, without errors.
- **Together with Cerea:** sign-in, refresh and sign-out with two kinds of provider, a coding-agent session and 13 agent cases, on Cerea's main of the day. The agent session's first run failed because the test computer was not connected (the test's identity provider had just been restarted), and two of the 13 cases first ran without the test connector; all passed when repeated. On a separate test stack the same 13 cases passed with a real model.

## The release itself

- The tag `v0.47.0` points at `ed030266`, and the [GitHub release](https://github.com/paoloviviani/Pystino/releases/tag/v0.47.0) is published.
- `ci` passed on that commit, and the image and stack workflows on the tag.
- The gateway and redaction images can be read without a login. The release tests of [Cerea 0.97.0](2026-12-23-release-cerea-0.97.0-evidence.md) ran against them.

## Not verified

- Live transcription over WebSocket.
- Many requests at once with sign-in tokens instead of API keys, or on routes other than chat completions.
- Restoring Authelia's volume when going back.
- `deploy/dev/smoke.yml` and the repository's own live-check scripts.

## Risks

- #138 changes how every `/v1` request uses the database.
- The gateway is briefly down during the upgrade.
- Going back needs one step before the version is changed. Who skips it finds a gateway that does not start; nothing is lost, and the step can still be run with the 0.47.0 files.

## Rollback

Pystino 0.46.1, after the downgrade to migration 0099 described in the [changelog](https://github.com/paoloviviani/Pystino/blob/main/CHANGELOG.md).
