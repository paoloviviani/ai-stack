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

On a test stack with the real Authelia 4.39 and Cerea 0.102.0, at `800eb5db`, which is all of #163, unless noted.

- **Upgrade from the published 0.51.0:** no database step (revision 0101 before and after); all users sign in and the seeded data is unchanged. Back and forward again at `bf3e3a37` (#162 merged).
- **Two users in a row:** 6 of 6 sign in. With 0.51.0 it was 5 of 10: every second one was refused. After a password reset right after creating a user, only the new password works (at `72a3ad5b`).
- **Names of deleted users:** created again and signed in, for a user deleted before or after their first sign-in, and for one deleted on 0.51.0.
- **A user locked out on 0.51.0** is let in by `docker compose restart authelia`, not by the update alone. The notes say so.
- **A chat answer and a coding session on each of two computers** through the gateway, with a scripted model. No warning or error in the gateway's log.
- **Reviews** by Opus: #162 twice, and the whole release once. Their findings are fixed, except one that is older and unrelated, see below.
- **CI** of #163: PENDING

## Not verified

- A real model provider: nothing in requests to models changed since 0.51.0.
- `scripts/` live checks against PostgreSQL and Valkey were not run; the test stack uses both.
- The spaCy and GLiNER images built in full from the release commit.
- Merging two users who both have a bundled login fails with an error and changes nothing. This was so before; not fixed.

## Risks

- **A restart is needed once** where a user is already locked out: the update alone does not make Authelia read its file again. The notes say how.
- The gateway announces a change to Authelia a second time, a second later. If the gateway stops within that second, the change is missed until the next one, as before.

## Going back

Put the files of 0.51.0 back. No database step.
