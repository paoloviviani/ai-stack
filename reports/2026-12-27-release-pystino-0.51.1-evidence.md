# Release evidence: Pystino 0.51.1

- **Date:** 2026-12-27, written before the tag.
- **Status:** the owner has asked for this release (2026-12-27). PENDING: tag and images. Not live, and no live upgrade is planned with it.
- **Commit:** PENDING, the merge of [#163](https://github.com/paoloviviani/Pystino/pull/163).
- **Paired with** Cerea 0.102.0 in its own deploy files. Cerea 0.103.0 will pin this release.

## What is in it

| PR | Summary |
|---|---|
| [#162](https://github.com/paoloviviani/Pystino/pull/162) | With the bundled Authelia: of two users created right after one another, the second can sign in too; the login name of a deleted user can be used again. |
| [#163](https://github.com/paoloviviani/Pystino/pull/163) | Version, notes, deploy files regenerated from the Cerea kit 0.102.0; a name left by a user deleted before this version is free too. |

Only deployments with the bundled Authelia are concerned. Nothing changes in requests to models, accounting or redaction.

## Verified

PENDING

## Not verified

PENDING

## Risks

- **A restart is needed once** where a user is already locked out: the update alone does not make Authelia read its file again. The notes say how.
- The gateway announces a change to Authelia a second time, a second later. If the gateway stops within that second, the change is missed until the next one, as before.

## Going back

Put the files of 0.51.0 back. No database step.
