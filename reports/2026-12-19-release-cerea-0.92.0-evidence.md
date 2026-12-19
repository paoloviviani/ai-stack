# Release evidence: Cerea 0.92.0

- **Date:** 2026-12-19.
- **Owner go:** "Have look into that. Then go ahead and release." (2026-12-19), covering everything merged since 0.91.1.
- **Pins:** Pystino 0.43.0 (released first, see its report `2026-12-19-release-pystino-0.43.0-evidence.md`).
- **Governing ADRs:** 0147 (chat tool permissions, Auto), 0141 (code mode), 0115, 0075; backlog C313, C314, C287, and the dictation bug.

## What is in it

| PR | Summary |
|---|---|
| #708 | Auto for the chat's tools (C313): the administrator chooses Allow (default) or Auto for the chat; Auto = a decision model reviews each writing call through Pystino's `/v1/decisions`, allows or escalates to a card, never refuses. Applies to the main loop, sub-agents and background tasks. Unattended runs say plainly that a call cannot be used. |
| #707, #709 | Code mode (C287): `execute_code` in the server sandbox can call the conversation's tools through a `tools` module (file bridge, same approval path). Instance-wide switch `CHAT_CODE_MODE`, **on by default**. #709 rewords the instruction so models choose it for filtering and joining. |
| #706 | Dictation: when the server refuses `verbose_json` (vLLM Voxtral), the recorded-clip path asks again for plain JSON. |
| #705 | galopin engines as manifests (C314): goose and Vibe read by one generic engine; byte-identical generated configs. Claude's engine is written but refused. |

## Verified

- CI green on every merged PR (full e2e on #706); the release gate (`release.sh`: CI and kit on the release commit, tag, images, anonymous pull, fresh-kit sign-in `E2E_OK`, upgrade check from 0.50.0) is the proof of the release itself and is reported in the thread.
- Code mode evaluation, local, on demand, through the live gateway, 3 repeats, 5 cases, code mode on against off. With the #709 wording the model chose code mode where it should in 6/9 (Qwen4) and 9/9 (Sonnet 5.5), and never where a plain call was enough (0/6); all runs correct. Bulk lookups cut completion tokens by about 78% (Qwen4) and 90% (Sonnet), time by about 67% and 73%. Cost: about 560 (Qwen4) to 780 (Sonnet) extra prompt tokens per request when code mode is on.
- The dictation fix reproduced on live (two 400s from Voxtral for `verbose_json`) and the new test fails without it; live streaming dictation through Voxtral was confirmed by the owner on 2026-12-18.
- galopin: generated goose and Vibe configs are byte-identical to the old renderers.

## Not verified

- **Code mode against a real sandbox manager.** The evaluation ran code in a local Python process: the real file-bridge latency, the exec limits and the approval card for a nested call were exercised by tests only, not on a stack.
- **Auto for the chat against a real decision model in a live turn.** Unit and component tests only; Granite Guardian has not judged a real chat tool call. The evaluation of how well it judges is not done.
- The real goose and Vibe suites were not run locally (CI runs them); Claude's engine mode names are unchecked and the engine is not offered.
- The dictation fallback itself was not run against live Voxtral after the change (live dictation works through the streaming path).
- Desktop builds: attached by the release script when runners are available.

## Risks

- **Code mode is on by default** and unproven on a real stack; the switch is Administration → Assistant → Code mode (`CHAT_CODE_MODE=false`). A model can now run more of its work inside the sandbox; tools set to ask still ask, but a nested card has only been tested in code.
- **Auto sends command text and tool arguments to the decision model** (same data-egress as the agents' reviewer) and bills it to the user's quota; the default stays Allow.
- galopin changed: agent machines need the update line re-run (`agent/LAST_CHANGED` says 0.92.0).
- The batch pulls in Pystino 0.43.0: API-key quotas now enforced (live has none), migration 0095, a 300 s breaker limit.

## Rollback

Cerea 0.91.1 with Pystino 0.42.0 (the migration's extra column stays).
