# Release evidence: Cerea 0.94.1

- **Date:** 2026-12-20.
- **Owner go:** "Ok, wait for the code block fix, and then release pystino and cerea as patch" (2026-12-20 13:23 UTC).
- **Pins:** Pystino 0.45.1 (released first; see `2026-12-20-release-pystino-0.45.1-evidence.md`).

## Why a patch

Cerea 0.94.0 (SvelteKit 3) answered HTTP 500 on every page load that started the sign-in, for a deployment whose identity provider is on another origin: SvelteKit 3's `redirect()` refuses another origin unless told so. The live deployment hit it twice and was rolled back to 0.93.0 within minutes each time. The release gate did not catch it because the fresh-kit sign-in uses the bundled provider on the chat's own origin.

## What is in it

| PR | Summary |
|---|---|
| #736 | Sign-in and sign-out redirect to the provider with `redirect(302, url, { external: true })`. The redirect stays thrown so the framework adds the sign-in cookies. |
| #733 | A connector loaded under its longer name no longer reads "Could not load"; loading no longer picks the wrong connector when two names start the same way. |
| #734, #735 | Code mode: tool calls nested in exports, `tools.call` may return text; chat code blocks have no Run button where `execute_code` is offered. |
| #732 | Bulk project delete says it deletes the chats; the MongoDB driver is held at 7.10.1. |
| #731 | `CLAUDE.md` with the Opus code-review rule (no runtime change). |

## Verified

- #736: a new test that fails on the old code (the thrown external redirect), CI green, two Opus reviews (the first found that a returned Response drops the sign-in cookies; fixed). **Sign-in smoke test on an image built from `main`** with a provider on another origin, in a scratch container with its own database: `/login`, `/` and a protected page answered 302 to the provider's authorize page with the session and code-verifier cookies set (the old code answered 500).
- The release gate (`release.sh`: CI and kit on the release commit, tag, images, anonymous pull, fresh-kit sign-in `E2E_OK`, upgrade check from 0.50.0) is reported in the thread.
- MongoDB driver 7 against MongoDB 4.4: reported by the review as run by hand (1,282 tests passing on 4.4.30). CI does not test MongoDB 4.4.

## Not verified

- **Sign-out** with a provider on another origin was not exercised (it needs a session); the same option is used there.
- Sign-in was checked up to the redirect, not through the provider's login and the callback.
- #733 to #735 rest on CI and unit/component tests, not a manual run on a stack.
- The 0098 downgrade is not exact and was not tested.

## Risks

- The patch fixes the one external redirect found by reading every `redirect(` call; another SvelteKit 3 behaviour change that only shows with a provider on another origin would still be unseen until live.
- Pystino 0.45.0 (migration 0098) is already live, so a rollback to Pystino 0.44.0 needs the untested 0098 downgrade.
- Back up before a live upgrade; migrations go forward.

## Rollback

Cerea 0.93.0 with Pystino 0.45.1 or 0.45.0 (the Cerea images are independent of the gateway migrations; that is what live runs today).
