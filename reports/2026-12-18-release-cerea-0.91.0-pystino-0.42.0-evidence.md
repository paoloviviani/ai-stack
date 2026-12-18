# Release evidence: Cerea 0.91.0 and Pystino 0.42.0

- **Date:** 2026-12-18.
- **Owner go:** "release the current batch when ready" (2026-12-18).
- **Governing ADRs:** 0147 (chat tool permissions), 0100 (decision models, extended to local yes/no models), 0146 (streaming transcription, vLLM and OpenAI adapters).

## What is in it

| Repo | PR | Summary |
|---|---|---|
| Cerea | #699, #702 | Read-only connector tools always run without a card (ADR 0147), in the chat, helpers, background tasks, scheduled runs and connector pages (MCP Apps). The browser keeps its own gate. The permission menu now says what Ask does; "Per-tool settings…" became "Default for new chats…". |
| Cerea | #700 | Helpers (`delegate`) ask through the parent turn's card in Ask, instead of being refused. Their state is persisted while waiting and resumes after a restart. Allow is inherited. |
| Cerea | #698 | Mermaid diagrams inside Markdown documents and artifacts: read view, editor, shared links, Word and PDF exports (rendered in the stack's isolated browser; source as alt text). |
| Cerea | #697 | README comparison table refreshed and a "How Cerea compares" docs page, checked 18 December 2026. |
| Cerea | #701 | Kit example to run Voxtral Mini 4B Realtime and Granite Guardian 4.1 8B (W8A8) on one GPU with vLLM. |
| Cerea | #703 | Test-only fix: a race in the live-dictation e2e test (the product merge of typing and late words was correct). |
| Pystino | #101 | Decisions on a local yes/no model (log-probabilities into calibrated probabilities; opt-in by model kind Decision on an OpenAI-compatible provider). Live transcription from a vLLM upstream (vLLM's own realtime protocol, 24→16 kHz resampling) and an OpenAI pass-through. |

## Verified

- **CI:** green on every PR; full suites on the release commits.
- **ADR 0147 rules:** unit and e2e tests (read-only runs without a card, writing tools still ask, Playwright excluded); tests fail with the rule removed.
- **C317:** server tests with a real database, including resume after a restart, queueing of two helpers, grant carry-over and stop while waiting, plus an e2e test (allow and deny).
- **Mermaid:**
  - component and editor tests, and an e2e test in light and dark;
  - export integration against a real Gotenberg, the document service and Chromium; the PDF and .docx outputs were inspected;
  - nothing requested outside the app.
- **Live dictation test:** the old race reproduced at 4 of 20 runs; after the fix, 50 of 50 pass.
- **Local models on the A30**, through a Pystino built from #101 (not through this release's images):
  - **Voxtral:** 45 s of audio transcribed in 8.8 s; live first delta 0.85 s, completed 0.44 s after the audio ended.
  - **Granite Guardian:** P(risky) was 0.00003 for a benign command and 0.999999 for a destructive one, in about 0.25 s.

## Not verified

- These features haven't been used by the owner yet: helpers asking, the new permission wording, Mermaid exports.
- The OpenAI realtime pass-through was tested only against a fake server.
- The W8A8 Granite build is a community quantisation, checked on a few examples only.
- The kit's GPU example on cards other than the A30; the Dockerfile build was replaced by an equivalent image made by hand, because BuildKit's cache filled the disk.
- Mermaid in slide decks, PPTX and XLSX: not supported; diagrams stay code there.

## Risks

- **Read-only marks come from connectors.** A connector that mislabels a write as read-only gets no card (ADR 0147, trust note).
- **One unbroken live monologue of more than about 2 minutes** is cut on the A30 split (49% Voxtral, 45% Granite). The text so far is kept.
- **Mermaid's dependency** adds 93 packages to the lockfile; one existing tooling package moved a minor version.

## Rollback

Cerea 0.90.1 with Pystino 0.41.0 (current live: Cerea 0.90.0 + Pystino 0.41.0).
