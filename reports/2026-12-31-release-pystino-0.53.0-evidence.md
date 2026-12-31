# Release evidence: Pystino 0.53.0

- **Date:** 2026-12-31.
- **Status:** released 2026-12-31: tag `v0.53.0` on `3953aec` (the merge of release PR #182 on main, CI green), the `images` and `stack` workflows succeeded, `pystino-gateway:0.53.0` and `pystino-redaction:0.53.0-pattern` pull with no login, the GitHub release is out. The owner: "complete this redesign sweep, and then release at once, without waiting for me". Not live.
- **Tested commit:** main `014e77fa9` (unchanged until the release PR merged on top of it) (PRs 174 to 183 merged; #183 added showing a user's own API key again, behind a flag that is off by default and a data migration `0103`). The release PR (#182) is main plus the release commit. The first test round ran on `a206e84`; the upgrade, the way back and the keys were repeated on `014e77fa9`. Paired with Cerea 0.107.0. If the Cerea half finds a Pystino fault, it is fixed in this release and the tests below are repeated for the change.

## What is in it

Web search with one table per group (new data migration `0102`), a readability pass on the console, Quotas / API keys / User profile replacing Overview, one Privacy page for users, a "Back to Cerea" link in the console, prices that ask only for the rates a model's kind is billed by (an image model imported with a typed token price needs both rates), and smaller fixes. The changelog section of the release PR is the list.

## Test round (scratch stack: Cerea 0.107.0 and Pystino 0.52.0 first, then the gateway image built from the tested commit)

| Case | Result |
|---|---|
| **Upgrade 0.52.0 to this commit, migrations `0102` and `0103`** | **Passed**, on PostgreSQL, with groups made for it. A group granted exactly one active search model and with none chosen now has it chosen. A group granted two stays Off and keeps both grants. A group that had chosen one keeps its choice. A group granted only an inactive search model stays Off with its grant. A group with no grants is unchanged. A key made before the upgrade still worked afterwards. |
| **The documented way back** (`docker compose stop gateway`, then `docker compose run --rm migrate alembic -c apps/gateway/alembic.ini downgrade 0101`, then the 0.52.0 files) | **Passed**, repeated on the new commit: the downgrade ran 0103, then 0102, to revision 0101 in one command, the search choices stayed, and 0.52.0 started healthy on that database (with the key flag still set in its environment). |
| **API keys, flag off (the default)** | **Passed.** A key can be created; showing a key again answers 404 for a new key and for one made before the upgrade. |
| **API keys, flag on** | **Partly.** With `GATEWAY_SHOW_API_KEYS=true` the gateway needs the variable in its environment: the Cerea 0.107.0 kit does not pass it (its next release does), so a compose override was used, as the Pystino docs say. Showing a key again then answered 403 `sign_in_again` for a script's session, for both a new key and one made before the upgrade. Not repeated here: showing a key after a fresh sign-in in the browser, the audit entry, revoking, and turning the flag off (the feature's author ran those in a browser against PostgreSQL, Valkey and Authelia 4.39; see PR #183). |
| **Console** | Opens on **Quotas**; the account menu and the **Back to Cerea** link are there on a desktop; the admin pages, including **Web search**, load. A phone-width load of the first page worked (text read, not looked at in detail). |

## Not verified

- The *Who searches with what* table on screen: the test search models were rows without a real search backend, so the page showed none. The migration result was read from the database.
- Showing an API key again after a fresh sign-in, the audit entry and the flag turned off: only the author's own browser run exists. Sign-in with GitLab or Entra.
- A real search backend, and a search through `/v1/search`.
- An image model imported with a typed token price (the new both-rates rule): only the unit tests ran.
- Safari, a real phone, a real detection service, a real password change on Authelia (not run by the console threads either).
- The Privacy page, Quotas, API keys and User profile pages beyond loading.
- The pairing with the Cerea half (Cerea PR 989 and the rest): tested with the Cerea release.

## Risks

- With the key flag on, the database together with `GATEWAY_SECRET_KEY` gives the stored keys. Pystino's own `deploy/` in 0.53.0 does not pass `GATEWAY_SHOW_API_KEYS` through `.env` (it is generated from the older kit): use a compose override; the notes say so.

- **Going back to 0.52.0 needs the downgrade step first** (one command, to revision 0101, which covers `0102` and `0103`), as the changelog says; without it 0.52.0 does not start on the new database. The step was tried on the final content.
- A group granted several search backends stays Off until an administrator chooses; a group with one starts searching. The changelog says to check the table after the update.
- The console's navigation changed (Quotas, API keys, User profile, one Privacy page): users will notice.
