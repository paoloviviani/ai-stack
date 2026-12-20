# Release evidence: Cerea 0.94.0

- **Date:** 2026-12-20.
- **Owner go:** "release the whole batch once ready" (2026-12-19 23:19 UTC) and "Go" (2026-12-20 07:32 UTC).
- **Pins:** Pystino 0.45.0 (released first; see `2026-12-20-release-pystino-0.45.0-evidence.md`).

## What is in it

| PRs | Summary |
|---|---|
| #719 | Select mode on the chats list (archive, unarchive, delete) and the projects list (delete, with the option to keep the chats). The sidebar is left for a follow-up. |
| #713 | Attachments can be sent without text. |
| #720 | Desktop: pairing is offered again for a computer removed in the /code panel. |
| #711, #714 | galopin: go-sdk 1.4.0; the pidfd is released in `pidAliveOwned` (fixes the flaky `TestUsage*`). |
| #712 | Dead frontend files and unreachable galopin functions removed (tech-debt pass). |
| #715-#718, #721-#729 | Dependencies: ESLint 9 flat config, in-range lockfile refresh, ws, sharp, MongoDB driver 7.10 (still supports MongoDB 4.4), openai 6.49, zod 4.6, vitest 5 with vitest-browser-svelte 3, the `$lib` alias replaced by `#lib` subpath imports, **SvelteKit 3**, ip-address, uuid 14, satori 0.67. |
| Pystino 0.45.0 | Eden AI and Melious become routers (migration 0098); routers name no region; dead code removed. |

## Verified

- CI green on the merged PRs; the release gate (`release.sh`: CI and kit on the release commit with the full suite, tag, images, anonymous pull, fresh-kit sign-in `E2E_OK`, upgrade check from 0.50.0) is reported in the thread.
- The MongoDB driver 7 upgrade: reported by the tech-debt thread as confirmed to work with MongoDB 4.4, with CI testing against 4.4. I did not repeat that check here.

## Not verified

- **No manual run of the new Select mode, the SvelteKit 3 build or the MongoDB driver 7 on a real stack by me;** they rest on CI (unit, component, e2e) and the fresh-kit sign-in.
- Behaviour on a real MongoDB 4.4 deployment with real data after the driver change, beyond CI's 4.4 test.
- Desktop pairing (#720) on a real machine; the desktop builds are attached by the release script when runners are available.
- Everything listed as not verified in the Pystino 0.45.0 report (migration 0098 on a real database).

## Risks

- **Many major upgrades in one release** (SvelteKit 3, MongoDB driver 7, openai 6, zod 4, vitest 5, ESLint 9). A regression that tests miss would show up in server rendering, database calls or request parsing; the fresh-kit sign-in and the upgrade check are the only run-time proof.
- galopin changed: agent machines need the update line re-run (`agent/LAST_CHANGED` says 0.94.0).
- Select mode deletes in bulk; the delete path already removes storage per chat, but bulk deletion of a large selection was not load-tested.
- Back up before a live upgrade; migrations go forward.

## Rollback

Cerea 0.93.0 with Pystino 0.44.0 (after the 0098 downgrade on the gateway database; not tested here).
