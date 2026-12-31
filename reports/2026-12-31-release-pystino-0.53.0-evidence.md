# Release evidence: Pystino 0.53.0

- **Date:** 2026-12-31.
- **Status:** prepared, **not released, not tagged**. The release PR is open and is not merged; the tag waits for the Cerea half of this batch (the owner: "complete this redesign sweep, and then release at once, without waiting for me"). The live stack is not part of it.
- **Tested commit:** main `a206e84` (PRs 174 to 181 merged). Paired with Cerea 0.107.0. If the Cerea half finds a Pystino fault, it is fixed in this release and the tests below are repeated for the change.

## What is in it

Web search with one table per group (new data migration `0102`), a readability pass on the console, Quotas / API keys / User profile replacing Overview, one Privacy page for users, a "Back to Cerea" link in the console, prices that ask only for the rates a model's kind is billed by (an image model imported with a typed token price needs both rates), and smaller fixes. The changelog section of the release PR is the list.

## Test round (scratch stack: Cerea 0.107.0 and Pystino 0.52.0 first, then the gateway image built from the tested commit)

| Case | Result |
|---|---|
| **Upgrade 0.52.0 to this commit, migration `0102`** | **Passed**, on PostgreSQL, with groups made for it. A group granted exactly one active search model and with none chosen now has it chosen. A group granted two stays Off and keeps both grants. A group that had chosen one keeps its choice. A group granted only an inactive search model stays Off with its grant. A group with no grants is unchanged. |
| **The documented way back** (`docker compose stop gateway`, then `docker compose run --rm migrate alembic -c apps/gateway/alembic.ini downgrade 0101`, then the 0.52.0 files) | **Passed.** The downgrade ran to revision 0101, the choices stayed, and 0.52.0 started healthy on that database. |
| **Console** | Opens on **Quotas**; the account menu and the **Back to Cerea** link are there on a desktop; the admin pages, including **Web search**, load. A phone-width load of the first page worked (text read, not looked at in detail). |

## Not verified

- The *Who searches with what* table on screen: the test search models were rows without a real search backend, so the page showed none. The migration result was read from the database.
- A real search backend, and a search through `/v1/search`.
- An image model imported with a typed token price (the new both-rates rule): only the unit tests ran.
- Safari, a real phone, a real detection service, a real password change on Authelia (not run by the console threads either).
- The Privacy page, Quotas, API keys and User profile pages beyond loading.
- The pairing with the Cerea half (Cerea PR 989 and the rest): tested with the Cerea release.

## Risks

- **Going back to 0.52.0 needs the downgrade step first**, as the changelog says; without it 0.52.0 does not start on the new database. The step was tried.
- A group granted several search backends stays Off until an administrator chooses; a group with one starts searching. The changelog says to check the table after the update.
- The console's navigation changed (Quotas, API keys, User profile, one Privacy page): users will notice.
