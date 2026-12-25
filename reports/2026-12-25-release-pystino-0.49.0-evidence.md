# Release evidence: Pystino 0.49.0

- **Date:** 2026-12-25, written before the tag; the status was added afterwards.
- **Status:** released on 2026-12-25 from `f590036dc`, the merge of #149. The owner's go: 2026-12-25, 11:13 UTC. `ci` passed on that commit; the image and `stack` runs on the tag passed, as the session that ran the release reported. Both images can be read without a login.
- **Tested commit:** main `0fa3a7fd`, on a built image. The release pull request, [#149](https://github.com/paoloviviani/Pystino/pull/149), adds the version, the regenerated deploy files, the notes and one sentence of documentation, and no other code.
- **Paired with** Cerea 0.99.0 in its own deploy files. Cerea 0.100.0 pins this release; see [its evidence](2026-12-25-release-cerea-0.100.0-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| #148 | Model cards say whether a model is public (`is_public`), so that a client can offer only models all users can use. No migration. |
| #149 | In the standalone deploy files, the two text-to-speech limits in `.env` now reach the gateway. The change itself came with Cerea 0.99.0's kit, from which these files are generated. |

## Verified

- **Upgrade of the gateway alone under the published Cerea 0.99.0, then with the new Cerea, back to 0.48.0, and forward again,** on the same data. Stored sign-ins kept working, sign-in to chat and console passed each time, and no table lost rows. The database stays at migration `0101`.
- **`is_public`** is on the cards of the list without a sign-in. Cerea's administration offered only public models for chat titles and refused a private one, and noticed when a chosen model was made private.
- **Usage and quotas** with accounting on: 69 requests of a scripted model were recorded and counted on a rule for each user on one model.
- **13 agent cases** through this gateway with a scripted model, and a run of the same cases with a real one; see Cerea's report.
- **An independent review** of #149: nothing that blocks; its two remarks on the texts are in.

## Known, not new

With quotas switched off (`GATEWAY_QUOTA__ENABLED=false`, as in the homelab preset) a quota can still be created and shows 0 used. Backlog P74.

## Not verified

- The standalone deploy files were generated and checked by their tests, not started.
- Speech with a real provider.
- The upgrade on a large database.

## Going back

Put the files of 0.48.0 back and run `docker compose up -d --wait`. No database step.
