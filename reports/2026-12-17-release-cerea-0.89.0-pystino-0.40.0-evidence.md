# Release evidence: Cerea 0.89.0 and Pystino 0.40.0

- **Date:** 2026-12-17
- **Owner go:** given on 2026-12-17: "release the whole batch, I'll test the released version, we'll patch in case". There is no further hands-on test before tagging.
- **Governing ADRs:** 0143 (background tasks), 0144 (Playwright MCP as the browser engine, amended to one engine and keep-latest trimming), 0145 (Pystino as an upstream, accepted, with costs from the upstream) and 0131 (browser approvals).

## What is in it

### Cerea 0.89.0

| Area | PRs | Summary |
|---|---|---|
| Browser | #666–#674, #678, #679, #681, #684, #680, #685, #686 | Playwright MCP is the only browser engine. The old `browse` loop and window runtime are removed. Cerea's gate sits in front of Playwright, and galopin sets the ceiling. |
| Desktop | #669, #682 | The app's own browser is driven by Playwright over the CDP bridge (Unix socket, per-start secret). The app pairs itself at first sign-in. |
| Background tasks | #658 | Chat sub-agents that outlive the turn: wake, needs-you, resume, at most 3 per user. |
| Connectors and chat | #659, #662, #664, #665, #650, #651, #656, #647, #648, #649 | Local connectors fixed (node path, re-initialise), Connectors page per computer, export with tool calls, the turn budget (80 rounds, 20 min, 2.5M tokens), and the earlier unreleased fixes. |
| Cloud environments | #668, #681, #687 | The chat's browser is parked until live view. Coding agents get stable Playwright 1.66.0 and Chromium. |
| Info dot | #686 | Shows the cached part of input tokens. |
| Flakes | #673, #675, #676, #677 | One flake reproduced and fixed. Three are fixed at their likely causes without a reproduction. |

The browser in detail:
- **Downloads** go into the chat.
- **Uploads** go from the chat or a shared folder, always staged as a copy and always asking first.
- **One browser per computer:** a second task gets "busy".
- **Open browser** is restored.
- **Scripts:** at most one card per chat, for any site. The model is told to use scripts only for reading.
- **Take-over** gives no card. An element the page doesn't label is named in the assistant's words.
- **Context:** the model sees only the latest page snapshot, and a single page over about 24k tokens is cut.
- **Files:** every file preview has a Download button.

### Pystino 0.40.0

| PR | Summary |
|---|---|
| #96, #97 | Chat flags in the users API; the admin router split. |
| #98 | A cost cap refuses a request whose known minimum price exceeds the remaining headroom (P50). |
| #99 | Pystino as a built-in upstream. Discovery keeps every model field (the general fix for missing `supported_features`). Each response to an authenticated caller carries `usage.cost` and `usage.cost_currency` for its own charge, and a downstream Pystino bills from that. The upstream's own provider costs are no longer passed through to callers. |

## Verified

- **CI:** full CI on every merged PR. The release batches ran as integration PRs #674, #688 and #689 with one run each. Pystino CI passed on #98 and #99.
- **Real model, real login, test stack:** the owner's prompt "Look up the first news on ilpost.it from the browser" was run through `browser_navigate` and `browser_snapshot` on Playwright and gave the correct answer in 2 calls.
- **Owner on a real Mac:** the ilpost lookup and the Improve timesheet task worked, including a take-over. Downloads into the chat worked. JavaScript ran with "allow on this site" (the behaviour before #686).
- **Real chain end to end:** the real galopin and real `@playwright/mcp` 0.0.87 were driven with a scripted model (#672, #679). This covered:
  - a Save card before any POST, and a decline sending nothing;
  - scripts asking, and leaving the site asking;
  - excluded tools not offered;
  - downloads, uploads from the chat and from a shared folder;
  - the busy browser between two chats.
- **Desktop app under Xvfb** (smoke, smoke2, smoke-playwright, re-run locally on the final batch):
  - the app's own browser runs on Playwright;
  - downloads land in playwright-out and never in ~/Downloads;
  - staged uploads work and a non-staged path is refused at the bridge;
  - take-over and hand-back work;
  - a fresh profile pairs at first sign-in.
  The macOS smoke passed on a GitHub macOS runner.
- **Cloud image** (built locally): an agent can `require("playwright")` from anywhere and the CLI works; Chromium launches and takes a screenshot; there is no chat-browser entry. The image smoke in images.yml checks this.
- **Two chained Pystino gateways:**
  - model fields carried over;
  - tools, streaming, image input and embeddings work through both;
  - privacy rules apply on both hops;
  - the ledgers agree on reported cost for chat (streamed and not), embeddings and images;
  - usage frames on streamed tool-call rounds pass through.
- **Token measurement:** snapshot trimming was measured on real pages. Rounds to the 2.5M budget went from 30 to 80 on GitHub and from 24 to 69 on docs.python.org.

## Not verified

- **No owner hands-on test of the final build:** Open browser, a form with Save, the per-chat script card, upload from the chat, two tasks at once, and pairing at first sign-in on a real Mac with a real identity provider. The owner tests the release.
- **Background tasks** (ADR 0143) have not been used by the owner, and have not been combined with the browser lease. The lease is tested between two chats only.
- **The info-dot token count** for a long tool turn: the owner's run showed 74,725 for about 35 rounds. Cerea, the gateway path and the upstream were each shown to keep usage, and the cause is not found. #686 adds the cached figure, so the next long turn will show it. It needs the owner's Pystino request log for 13:26–13:31 UTC on 2026-12-17.
- **Pystino cost reporting** on streaming Responses and Messages, and on transcription in text forms, is not covered; those use the typed price. A provider seeded from `GATEWAY_UPSTREAM__*` needs its type set to Pystino in the console to read reported cost.
- **Download in previews** has not been tried in the desktop app's save dialog.

## Risks

- **Every computer must update galopin** and run `galopin browser enable` again if it had the old browser. The desktop app replaces the old entry by itself at start; an old galopin shows "update galopin".
- **Token cost per browser task is higher** than the old loop's, because the chat model drives the browser. Trimming bounds it. Moving browser work to a cheaper background task is C311, later.
- **Scripts allowed for a chat can act on pages without the gate seeing it.** This is mitigated by the read-only instruction and the once-per-chat card.
- **Removed admin settings:** `CHAT_BROWSER_MODEL`, `_MAX_STEPS`, `_MAX_TOKENS` and `_MAX_SECONDS`. Deployments that set them get no effect.
- **Pystino responses now carry `usage.cost`** for the caller's own charge. Callers that compared whole usage objects may see a new field. Provider costs that used to pass through are removed.
- **macOS CI runners** were unreliable all day. Desktop artefacts at tag time may need re-runs.

## Release run (2026-12-17)

- **Pystino 0.40.0:** CI green on the release commit `fa844dd`. Tagged, images published, anonymous pull OK, release pins checked.
- **Cerea 0.89.0:** CI green on the release commit `a5d467b05` (ci, kit, desktop, opencode, vibe, goose). Tagged, and all six images built and published.
  - **Anonymous pull:** OK. The script's `docker manifest inspect` can't read the OCI manifests the images now use, so the step was resumed with `docker buildx imagetools inspect`; fixed in release.sh as a follow-up.
  - **Fresh-kit sign-in:** `E2E_OK`, with chat 0.89.0, documents 0.89.0 and gateway 0.40.0.
  - **Upgrade check:** `UPGRADE_OK v0.50.0 -> v0.89.0`, with chat, knowledge base and project data intact.
  - **Publishing:** `stable` moved to v0.89.0, the GitHub release is published, and the desktop preview builds are attached (macOS Apple silicon and Intel, Linux AppImage and deb).
  - **Interruption:** the release script was interrupted once by the operator after the tag and image dispatch (a misread log), and resumed with steps 4–7 only. Nothing was re-tagged.

## Rollback

Cerea 0.88.0 with Pystino 0.39.0, as the previous release. Live is still on those versions, and the live upgrade waits for the owner's word.
