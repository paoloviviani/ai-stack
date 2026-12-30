# Release evidence: Pystino 0.52.0

- **Date:** 2026-12-29.
- **Status:** released 2026-12-30: tag `v0.52.0` on `4b4ba05` (the release commit on main, CI green), the `images` and `stack` workflows succeeded, `pystino-gateway:0.52.0` and `pystino-redaction:0.52.0-pattern` pull with no login, the GitHub release is out. The owner said on 2026-12-29 "fix these, release and then stop", which covers Pystino first, then Cerea pinned to it, then the Mac app. The live stack is not part of it. Not live.
- **Tested commit:** main `e606f4d2` (PRs 169 to 173). Version 0.52.0 (a minor one: new features as well as fixes). Paired with Cerea 0.106.0.

## What is in it

| PR | Summary |
|---|---|
| [#169](https://github.com/paoloviviani/Pystino/pull/169), [#170](https://github.com/paoloviviani/Pystino/pull/170) | Users with the `byok` capability can set quotas on their own providers and models. Merging users and deleting an own provider with a quota work. |
| [#171](https://github.com/paoloviviani/Pystino/pull/171) | A cost quota on a provider billed at its reported cost counts the amount charged at once. |
| [#172](https://github.com/paoloviviani/Pystino/pull/172) | Users change their own password in the console (bundled Authelia), with an option to sign out the other sessions; a signed-out browser is sent back to the sign-in provider with `prompt=login`. The chat's half is a Cerea change. |
| [#173](https://github.com/paoloviviani/Pystino/pull/173) | A cost a provider reports in any currency is converted and charged; OpenRouter requests are recorded with their real cost (they ended as abandoned on PostgreSQL); the report by model shows the charge; the administrators' page of own providers names the right currency. New requests only, no migration. |

## Test round (fresh scratch stack, gateway image built from the tested commit, Cerea 0.106.0, PostgreSQL)

Nano was the model for the Cerea side. Quotas were switched on (`GATEWAY_QUOTA__ENABLED`; the kit's default is off, and with it off no quota counted anything: that is the existing setting, not a fault).

| Case | Result |
|---|---|
| **Own password, wrong current password** | **Passed.** 400 `wrong_password`. |
| **Own password, right current password** | **Passed.** 204; the first administrator's password (the kit's generated one) was accepted; signing in with the new one works through the bundled sign-in. |
| **Wrong passwords** | **Passed.** After five wrong passwords the sixth and later answer 429, and the right password is refused too while locked. How long the lock lasts was not tried. |
| **Sign out everywhere else, console** | **Passed.** The browser that asked stays signed in; a second browser's console session answers 401 afterwards. |
| **Signed-out browser comes back** | **Passed for the redirect.** Its old sign-in provider session got an authorization code, and the gateway sent it back to the provider with `prompt=login`; the console stayed signed out (401). The password form itself was not looked at. Only the bundled Authelia was tried. |
| **Sign out everywhere else, the chat** | **Not fixed with Cerea 0.106.0**: the second browser's chat stayed signed in (200) after the other sessions were signed out. The chat's half is a Cerea change that is planned for the Cerea release that pins this Pystino; it is tested there. |
| **#173, OpenRouter-style report** | **Passed** (stand-in upstream, not the real OpenRouter). A report of 7 credits on a provider billed at its reported cost, with a USD price and a USD to EUR rate of 0.5, was recorded as completed, cost 3.5 EUR, upstream cost 7 USD, source `provider_reported`, on PostgreSQL. |
| **#171, cost quota** | **Passed.** A cost quota counted 3.5 EUR per request (about 31.5 after nine, plus 7e-6 from one other request), not the catalogue price (0.00051), and refused requests once over. |

## Not verified

- A real OpenRouter request; a real Cortecs request. The stand-in upstream returns a fixed report.
- Quotas on a user's own provider (#169/#170) in a built image with a real provider and the `byok` capability: only the unit tests ran (the gateway's own CI).
- The change-password dialog in a browser (width, wording, phone), and the account menu entry.
- The password asked again with an external sign-in provider set up like the live one: not available here; only the bundled Authelia ran.
- The report by model and the administrators' page of own providers on screen.
- The chat's half of "sign out everywhere else" with a paired computer: with the Cerea release.

## Risks

- With Cerea 0.106.0 and this Pystino, signing out the other sessions does not sign out their chat. Until the Cerea release that carries the chat's half, the option does only what the console does.
- A cost quota on a provider billed at its reported cost may be reached sooner than before.
- Costs recorded for OpenRouter and foreign currencies change for new requests only; existing records are not rewritten.
- Going back to 0.51.2 needs no database step (no migration).
