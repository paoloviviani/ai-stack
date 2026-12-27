# Release evidence: Pystino 0.51.1

- **Date:** 2026-12-27, started before the tag, completed after it.
- **Status:** released 2026-12-27 on the owner's go: tag `v0.51.1` on `28b8861b`; the images `pystino-gateway:0.51.1` (`sha256:a8f4ed84…`) and `pystino-redaction:0.51.1-pattern` (`sha256:3ab37a25…`) pull without a login. The published images are built again from the tag; the tests below ran on candidates built from the same code. Not live, and no live upgrade is planned with it.
- **Commit:** `28b8861b`, the merge of [#163](https://github.com/paoloviviani/Pystino/pull/163).
- **Paired with** Cerea 0.102.0 in its own deploy files. Cerea 0.103.0 will pin this release.

## What is in it

| PR | Summary |
|---|---|
| [#162](https://github.com/paoloviviani/Pystino/pull/162) | With the bundled Authelia: of two users created right after one another, the second can sign in too; the login name of a deleted user can be used again. |
| [#164](https://github.com/paoloviviani/Pystino/pull/164) | An image model can be priced per image alone; a price of 0 per image counts as a price; the model page fits a phone. |
| [#163](https://github.com/paoloviviani/Pystino/pull/163) | Version, notes, deploy files regenerated from the Cerea kit 0.102.0; a name left by a user deleted before this version is free too. |

The first fixes concern only deployments with the bundled Authelia. Nothing changes in requests to models, in what they cost, or in redaction.

## Verified

On a test stack with the real Authelia 4.39 and Cerea 0.102.0. The first four points at `800eb5db`, the image prices, the accounting and the model page at `19cd9994`, which is all of #163 with #164 merged in, unless noted.

- **Upgrade from the published 0.51.0:** no database step (revision 0101 before and after); all users sign in and the seeded data is unchanged. Back and forward again at `bf3e3a37` (#162 merged).
- **Two users in a row:** 6 of 6 sign in. With 0.51.0 it was 5 of 10: every second one was refused. After a password reset right after creating a user, only the new password works (at `72a3ad5b`).
- **Names of deleted users:** created again and signed in, for a user deleted before or after their first sign-in, and for one deleted on 0.51.0.
- **A user locked out on 0.51.0** is let in by `docker compose restart authelia`, not by the update alone. The notes say so.
- **Image prices:** a model that discovery imports at 0, and one priced at 0 by hand, show €0.00 and no warning; one without a price still says so. A rate per image, and rates by size, save with empty input and output and are kept. A model with no rate per image, and a text model, still need their token rates.
- **Accounting of image requests,** against a stand-in for a provider: 5 of 5 right (per image, free, by size, and a size that is not listed, which takes the highest rate), with the number of images; €0.39 expected and charged.
- **The model page at 412 pixels** with a price history does not scroll sideways, on three pages.
- **Start, sign-in and answers:** a chat answer and a coding session on each of two computers with a scripted model at `800eb5db`; at `19cd9994` the start, three sign-ins and a chat answer. No warning or error in the gateway's log.
- **With Mistral 5 Nano** at `800eb5db`: the agent cases and chats of the Cerea 0.103.0 test ran through it without a fault.
- **Reviews** by Opus: #162 twice, #164 once, and the release without #164 once. Their findings are fixed, except one that is older and unrelated, see below.
- **CI** of #163: green on `19cd9994`; the merge has the same files.

## Not verified

- The real Cortecs API, whose free image model showed the fault.
- Above the price history, an image model still reads "€0.00 in / €0.00 out"; the table below is right. Not fixed.
- `scripts/` live checks against PostgreSQL and Valkey were not run; the test stack uses both.
- The spaCy and GLiNER images built in full from the release commit.
- Merging two users who both have a bundled login fails with an error and changes nothing. This was so before; not fixed.

## Risks

- **Logins of users deleted before 0.51.1, before their first sign-in, are not removed by the update.** The changelog says how to find and remove them.
- **A restart is needed once** where a user is already locked out: the update alone does not make Authelia read its file again. The notes say how.
- The gateway announces a change to Authelia a second time, a second later. If the gateway stops within that second, the change is missed until the next one, as before.

## Going back

Put the files of 0.51.0 back. No database step.
