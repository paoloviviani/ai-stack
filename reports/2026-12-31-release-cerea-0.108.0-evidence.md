# Release evidence: Cerea 0.108.0

- **Date:** 2026-12-31.
- **Status:** test round done; **not released, not tagged**. The owner said on 2026-12-31 "complete this redesign sweep, and then release at once, without waiting for me". The live stack is not part of it. The version (0.108.0, a minor one) and the final list are set when the release PR is made.
- **Tested commit:** the head of PR #994 (`60f6f2160`), which holds the last settings changes, the fixed Auto policy and two fixes in galopin; its base is current main (`bebb9efed`). Main must hold the same content when the tag is made; this is checked before tagging.
- **Gateway:** Pystino 0.53.0 (release PR open, tested in [its report](2026-12-31-release-pystino-0.53.0-evidence.md); tagged only after this round found no Pystino fault, and it found none).

## What is in it

The settings redesign (the Settings and Resources pages, the web app's and the Mac app's menus), one fixed policy for Auto, the removal of four settings (how replies appear, direct paste, showing hidden values, background access for schedules) and of the user's choice of document reader (they follow the administrator's default), the web search choice per group (Cerea's half; Pystino's table), the kit passing `GATEWAY_SHOW_API_KEYS` through `.env` (Pystino 0.53.0's feature), and two fixes in galopin that the release notes announce only as "update galopin on every computer". The changelog of the release PR is the list.

## Test round (scratch stack at Cerea 0.107.0 and Pystino 0.52.0 with a chat made, upgraded in place to the candidate images and kit files; Nano as the model; a real opencode 2.6.0 computer with the galopin of the commit)

| Case | Result |
|---|---|
| **Upgrade from 0.107.0** | **Passed.** The kit files were replaced and the images set to the candidate; the stack came up healthy, the gateway database went to revision `0103`, a chat made before the upgrade opened with its history, and a new turn in it was answered (it remembered the word). No error-level line in the chat's log; the route to the model host was unchanged. |
| **Auto policy, no approval model set up** | **As decided.** A read-only listing (`ls *.md`) and a shell write (`touch`) each showed a card: without an approval model, commands ask, harmless listings included (the same as before this release). The release notes say so. |
| **Auto policy, reviewer switched on but its model cannot answer decisions** (a stand-in) | **As described.** `ls *.md` ran with no card; the shell write `touch` showed a card. |
| **Auto policy, the agent's own edit tool** | **Passed.** On Auto, opencode created a file with its write tool, with no card, both with no approval model set up and with the reviewer switched on but unable to answer. (The earlier "write" that asked was a shell command: `touch`.) |
| **Auto policy, a safe and a risky command with a working approval model** | **Not verified.** The only decision model on this host is the live gateway's Guardian, which the scratch stack cannot reach (separate Docker networks; no connection was made to live), and the stand-in cannot answer decisions. The automatic tests of the approval service and the decision table cover it; they are in the CI of the release PR. |
| **The two galopin fixes** | **Checked on the real galopin; the details are in the private security reports.** Not run beyond the PR's own tests: the parts that need a Vibe or goose computer. |
| **The four removed settings, the document reader choice** | The Settings pages that remain (Appearance, Application, Web, Resources) load and show none of them (read as text, not looked at in detail). |
| **Showing API keys: the kit passes the flag** | **Passed.** `GATEWAY_SHOW_API_KEYS` set in `.env` reaches the gateway with the new kit files (with the 0.107.0 kit a compose override was needed). The key flow itself is in Pystino's report. |
| **Sign-in exchange with the built image** | Same answer as before (400 from the provider's side of the callback). |

## Documentation check (house rules)

- **Docs vs the removed settings:** the Cerea docs have no page for direct paste, showing hidden values or how replies appear. `docs/schedules.md` and others describe "background access" as the access a sign-in leaves for schedules, tasks and the approval model: that concept stays, so those pages are still right (to be re-read when the final list of changes arrives).
- **Backlog:** the rows P85 (own password), P88 (one web search choice per group), P89 (API keys shown again) and C453/C455 say "Merged": they move to "Released in …" with the release. The rows for the settings redesign and the Auto policy are set from the settings thread's list (to be checked against the release).
- **ADRs:** ADR 0180 (any supported agent on a computer) is Accepted, nothing built, and stays out of this release: correct. The ADRs for the Auto policy and web search per group: to be checked against the final list.
- **GitHub issues:** to be compared with the backlog after the final list; not done yet.
- **Not current yet (known):** this report must be updated with the settings thread's full list of behaviour changes and docs, which comes with its merge commit.

## Not verified

- A sign-in provider like the live one (only the bundled one), Safari, a phone, a Mac.
- The settings and resources pages in detail (screens were not walked through), the Mac app's menus.
- A real web search with the per-group choice (Pystino's report).
- The release script's own checks (fresh-kit, upgrade check from the oldest release) run at release time.

## Risks

- Users who had picked a local document reader now follow the administrator's default: administrators should check where it runs.
- Auto asks for commands and secrets when its approval model is missing or does not answer.
- Four settings are gone, and a user who changed them loses that choice.
- Computers need the new galopin (the notes say so).
