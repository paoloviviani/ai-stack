# Release evidence: Pystino 0.45.0

- **Date:** 2026-12-20.
- **Owner go:** "release the whole batch once ready" (2026-12-19 23:19 UTC) and "Go" (2026-12-20 07:32 UTC).
- **Paired with:** Cerea 0.93.0. Cerea releases that pin it follow.

## What is in it

| PR | Summary |
|---|---|
| #121 | Eden AI and Melious are marked as routers, and routers name no region (OpenRouter and Cortecs lose theirs in the built-in catalogue). **Migration 0098** sets `kind = router` on existing Eden AI and Melious providers still marked provider; downgrade reverses it. |
| #122 | Lock-only bump of joserfc, urllib3 and certifi. |
| #123, #124 | Removal of unreferenced helpers and symbols (tech-debt groups B and C of P58, as agreed by the owner). Kept on purpose: `connect_unix_socket`, `UpstreamStream`, `BundledUserCreateRequest` and the redaction service's `SCORE` attribute. |

## Verified

- CI green on the main commits of every merged PR.
- #121: full gateway suite 4235 passed with 4 stale assertions about the old kind and region, fixed in the PR; the affected files then pass, ruff clean.
- `release-pin --check` passes; deploy tests 13 passed.

## Not verified

- Migration 0098 on a copy of the live database; the console tests for #121 were not run locally (CI covers them).
- Live checks (`scripts/*_live.py`) were not run. The removals in #123 and #124 are checked by CI and the unreferenced-symbol analysis, not by a running stack.

## Risks

- **Migration 0098 changes provider kinds** on existing Eden AI and Melious providers, which can change where the console lists them and what groups of settings they offer. It is reversible by downgrade.
- Removed symbols: something reached only through dynamic lookups would fail at run time, which tests may not reach.
- Back up before a live upgrade; migrations go forward.

## Rollback

Pystino 0.44.0 (run the 0098 downgrade or leave the kind change; 0.44.0 works with kind router).
