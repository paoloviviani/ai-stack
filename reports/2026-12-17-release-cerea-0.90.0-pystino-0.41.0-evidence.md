# Release evidence: Cerea 0.90.0 and Pystino 0.41.0

- **Date:** 2026-12-17.
- **Status:** released 2026-12-18 (owner go: "Release then").
- **Governing ADR:** 0146 (streaming transcription, accepted 2026-12-17: no emulation, Mistral first, no new settings), with 0145 for Pystino to Pystino.

## What is in it

| Repo | PR | Summary |
|---|---|---|
| Pystino | #100 | `GET /v1/realtime?intent=transcription&model=…`, the OpenAI Realtime transcription contract. Offered only for models with a native live mode (`realtime_transcription` in supported_features); others get 409 at the upgrade. Mistral adapter. Pystino-to-Pystino pass-through with the upstream's reported cost. One usage row per session (`transcription_realtime`), billed on audio seconds received, with a cost-cap reservation and top-ups. Limits are constants. `websockets>=15` is declared, but it was already installed through uvicorn. |
| Cerea | #692 | Live dictation. A same-origin, session-authenticated relay (`/api/transcribe/live`) opens Pystino's socket with the user's token and stores no audio. The text grows in the composer, is never auto-sent and is marked dictated. Any refusal falls back to the file route. The code agent's composer gets the same. |
| Cerea | #693 | Agent composer on phones: microphone, stop and send are in one row and no longer overlap. The mode pills scroll clear of them. |

## Verified

- **CI** is green on both PRs, including Cerea e2e against a mock realtime gateway.
- **Pystino:** 45 realtime tests against real uvicorn and a fake Mistral built from Mistral's docs. They cover the event mapping, refusals, metering on normal end, abort and upstream error, the reservation, every limit, and two in-process gateways with the upstream's cost billed downstream.
- **Cross-check:** Cerea main (`18cbbb4e1`) against the real Pystino main (`132ae33`), with the fake Mistral and headless Chromium running the real AudioWorklet path. All six checks passed:
  1. live text grows in the composer from deltas;
  2. stop leaves the text, nothing is sent, and the sent message carries the dictated mark;
  3. one usage row (`transcription_realtime`, `measured`, 0.4615 s = 22152 bytes relayed, 0.004615 EUR);
  4. a non-live model gets 409 and file mode;
  5. a revoked key falls back cleanly to file mode;
  6. an upstream drop (1011) keeps the text, and the row is `upstream_error`, billed for the audio received.
- **#693:** a browser-layout test at 412 and 360 px in every state shows no overlap; screenshots were reviewed.

## Not verified

- No real Mistral session (no key here). Open questions: 24 kHz acceptance, the EU host serving the realtime path, close and error codes, and timing under load. The owner's deployment is the first real test; a live test exists behind `MISTRAL_API_KEY`.
- No real speech, Safari, desktop app (Electron) or phone microphones. The cross-check used a synthetic tone.
- No OpenAI passthrough adapter yet (planned second).

## Risks

- If Mistral's live API differs from its docs, live dictation fails at start and falls back to the file route, so the user still gets a transcript.
- A session opened and closed with no audio writes a zero-cost row (harmless noise in the ledger).
- The per-user session limit (3) is counted per gateway worker process.
- The first words spoken while the socket opens (under a second) are not in the live text.

## Release run (2026-12-18)

- **Pystino 0.41.0:** CI green on `08fe96f`, tagged, images published, anonymous pull OK, and the `stack` workflow on the tag succeeded.
- **Cerea 0.90.0:**
  - release checks: `E2E_OK` with gateway 0.41.0, and `UPGRADE_OK v0.50.0 -> v0.90.0` with chat, knowledge base and project data intact;
  - publishing: `stable` moved, the GitHub release is published, and the desktop preview builds are attached.

## Rollback

Cerea 0.89.1 with Pystino 0.40.0 (current live).
