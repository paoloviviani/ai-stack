# ADR 0146: Streaming speech-to-text

- **Status:** Accepted (owner, 2026-12-17), with the decisions below. Released: Pystino 0.41.0 (#100) and 0.42.0 (#101); Cerea 0.90.0 (#692, live dictation).
- **Owner's words (2026-12-17):** streaming transcription is "a useful pystino feature in general"; "start already with streaming". The first client is Cerea's composer (a later Cerea change).
- **Related:** ADR 0113/0114 (privacy pipelines and rules), ADR 0039 (redaction rules only), ADR 0008 amendment (self-hosted zero price), ADR 0145 (Pystino as an upstream), the batch route `POST /v1/audio/transcriptions` (`routers/transcription.py`, `gateway/audio.py`), quota P50 (a cost cap's headroom must hold the request's minimum).

## Context

Pystino has `POST /v1/audio/transcriptions` and `/translations`: one multipart upload, one reply, never streamed (`stream=true` is refused with `stream_unsupported`). It is metered by audio seconds (`usage_records.audio_seconds`, `audio_seconds_source` = `upstream` | `measured` | `estimated`), priced per minute (`model_prices.per_minute`), reserved before the call from the file's measured duration (`TokenCounts(audio_seconds=...)` through the quota engine's `check_and_reserve`), and gated by access groups. Privacy: audio cannot be screened, so the only control is `transcription.allowed_under_redaction` (refuse callers under an active redaction rule). The gateway has no WebSocket route today.

The want: a user speaks, text appears while they speak, any authenticated client can do it, the first being a chat composer. A batch upload cannot give that: the text arrives after the audio ends.

## What upstreams offer (researched 2026-12-17)

**OpenAI.** Two separate things.
1. *Realtime transcription session* (live audio in). `wss://api.openai.com/v1/realtime?intent=transcription`, no `model` in the URL. The client sends `input_audio_buffer.append` (base64 PCM16, 24 kHz mono; the docs' examples use 100 ms frames), `input_audio_buffer.commit`, and configures with `session.update` (`type: "transcription"`). The beta name `transcription_session.update` is not on the current guide; the current guide uses `session.update`. Server events: `input_audio_buffer.committed`, `conversation.item.input_audio_transcription.delta` (`delta`), `...completed` (`transcript`), `...failed`. The guide's recommended model is `gpt-live-transcribe`: deltas while speaking, one final per commit, no server VAD (`turn_detection` omitted or null; the client runs its own VAD and commits), later deltas may revise earlier text, and a `transcription.delay` knob (`minimal` to `xhigh`). `gpt-transcribe` is commit-based and may emit deltas before completion. Browsers get an ephemeral secret from `/v1/realtime/client_secrets`. Not covered on the page I read, so unverified: session maximum duration, usage fields on `completed`, noise reduction, `input_audio_buffer.clear`. Source: developers.openai.com/api/docs/guides/realtime-transcription (the old platform.openai.com URL redirects there).
2. *`stream=true` on `/v1/audio/transcriptions`* (finished file in). SSE `transcript.text.delta`, then `transcript.text.done`; supported by `gpt-transcribe` and, until their shutdown on 2027-02-26, `gpt-4o-transcribe` and `gpt-4o-mini-transcribe`; not `whisper-1`. The page says it "works for completed recordings, not live audio". Source: developers.openai.com/api/docs/guides/speech-to-text.

**speaches 0.9.0-rc.3** (read from the pulled image: `src/speaches/realtime`, `routers/realtime_ws.py`, `routers/stt.py`; and run).
- It has `WebSocket /v1/realtime?model=&intent=transcription&language=&transcription_model=`, OpenAI-shaped: `session.created`, `input_audio_buffer.speech_started/speech_stopped/committed`, `conversation.item.input_audio_transcription.completed` (with `usage: {type: duration, seconds}`), `session.update`. Not `transcription_session.update`. Input is base64 PCM16 at 24 kHz; `session.update` refuses `input_audio_format`.
- **It emits no deltas.** It is the emulation of option (a) below, inside speaches: Silero VAD (default `server_vad`, threshold 0.9, 550 ms silence) cuts a segment, the segment is sent whole to its own batch transcription, one `completed` per segment. Live partial text is therefore impossible through it; the latency is the segment's speech length plus the batch time.
- **It does not work out of the box in this image.** With defaults, its internal loopback transcription call fails (`AssertionError: fastapi_middleware_astack not found`, then `APIConnectionError`) and the session dies at the first commit. Setting `LOOPBACK_HOST_URL=http://127.0.0.1:8000` fixes it. An owner who runs speaches would need that variable.
- Fixed 30 minute session cap (`OPENAI_REALTIME_SESSION_DURATION_SECONDS`).
- Its batch route supports `stream=true` (SSE) for finished files: option (b) only.

**Mistral Voxtral.** A native live WebSocket, not OpenAI-shaped: `wss://api.mistral.ai/v1/audio/transcriptions/realtime?model=voxtral-mini-transcribe-realtime-3` (earlier docs name `...-2602`), `Authorization: Bearer`. Client: `session.update` (`audio_format {encoding: pcm_s16le, sample_rate}`, `target_streaming_delay_ms` 80..1200 in steps of 80, or 2400, default 480; `language`, `context_bias`, `diarize`, `turn_detection`; frozen after the first audio), `input_audio.append` (base64), `input_audio.end`. Server: `session.created`, `session.updated`, `transcription.text.delta` (append-only: "deltas never correct earlier text"), `transcription.segment` (diarized), `turn.*`, `transcription.done` (`text`, `segments`, `language`, `model`, `usage`), `error`. Browsers use short-lived (about 60 s) `rt_*` tokens. Limits and pricing are on pages I did not read. Source: docs.mistral.ai/studio/audio/speech-to-text/transcribe-in-realtime.

**Summary.** The two hosted engines stream natively with sub-second deltas and different wire protocols. The self-hosted engine this deployment runs does not stream: only whole-segment results. For self-hosted and batch-only upstreams, Pystino has to do the streaming itself.

## Evidence (spike, 2026-12-17)

Setup: speaches `0.9.0-rc.3-cpu` in its own container limited to 4 CPUs, `int8`, models `Systran/faster-whisper-small` and `-medium`; the first 40 to 60 s of a public-domain LibriVox reading (The Art of War, mp3 from archive.org), converted to PCM at 16 and 24 kHz, fed at real-time pace. The box was **shared and loaded** (load average 5 to 11 on 7 cores during the runs; other workers running), so these numbers are pessimistic and noisy: an order of magnitude, not a benchmark. Runs under `flock /tmp/heavy.lock.b`; container removed afterwards.

Batch transcription time per segment (median of 5, wall time of one HTTP call, `language=en`):

| Segment | small | medium |
|---|---|---|
| 1 s | 2.1 s | 7.4 s |
| 2 s | 2.1 s | 8.0 s |
| 3 s | 2.2 s | 8.4 s |
| 5 s | 2.4 s | 8.0 s |
| 10 s | 2.5 s | 9.1 s |

The time hardly depends on segment length: Whisper pads every request to a 30 s window, so there is a floor of about 2 s (small) and 7 s (medium) here. **A 1 s segment costs as much as a 10 s one**, so shorter segments buy nothing; the floor bounds the cadence.

speaches' own realtime WebSocket (with the loopback fix), 24 kHz PCM at real-time pace, 40 s of audio:
- small: the first speech segment (8 s long) was committed at 8.1 s and its `completed` arrived at 14.1 s; later segments completed 0.4 to 2.7 s after commit. Text only ever appears after a pause, as a single `completed` per segment.
- medium: only the first segment completed within 90 s (25 s after its commit); the rest were still queued. Not usable on this CPU, at this load.
- No deltas in any run.

Emulation prototype (segment-and-batch path, standalone client script, plain batch route): an energy VAD cuts at 500 ms of silence or at 8 s, and the open segment is re-transcribed every 1 s as a partial, calls in sequence.
- small: partial calls median 2.5 s (p90 3.1 s), so the displayed text lags the speaker by about 3 to 4 s (call time plus waiting for the previous call). Finals median 3.2 s. Partial text was good ("Recording by Moira Fogarty.").
- medium: partial calls median 6.6 s, lag 7 to 9 s. Better on names, but partials of short windows can be wrong ("It is a subject of ink").
- Cuts at the 8 s cap split words ("o find out how you can volunteer"). A production path must cut on pauses with overlap, or hold back the last unstable words (see local agreement below).

**Reading.** On CPU, live partials from Whisper work but lag 3 to 4 s (small) and 7 s or more (medium); the floor is the 30 s window, which a GPU shrinks to tens of milliseconds, so the same design gives sub-second lag there (not measured). Hosted native engines document deltas on a few hundred ms delay (Mistral: default 480 ms target; not measured here). On CPU the product is "text appears a few seconds behind", fine for a composer, not for captions.

## Options

All options keep the existing model resolution, access groups and routing: a transcription model resolves to a provider and an upstream model exactly as for the batch route.

**(a) OpenAI-compatible Realtime transcription WebSocket**, `GET /v1/realtime?intent=transcription` (upgrade). The public contract is OpenAI's (`session.update`, `input_audio_buffer.append/commit`, `conversation.item.input_audio_transcription.delta/completed/failed`, `error`), so OpenAI realtime client libraries work against Pystino, and a Pystino in front of Pystino (ADR 0145) works unchanged. Behind it, one adapter per upstream kind:
1. *OpenAI-realtime upstream* (OpenAI): pass through, translating the model name and substituting our key.
2. *Mistral realtime*: translate events both ways (`input_audio.append`/`input_audio.end`, `transcription.text.delta`, `transcription.done`).
3. *Batch-only upstream* (the self-hosted case, and every hosted engine without a live socket): emulate in Pystino. VAD-segment the incoming PCM, transcribe closed segments through the existing `upstream.transcribe` path and, on self-hosted upstreams only, re-transcribe the open segment on a tick to produce partial text.

**(b) SSE `stream=true` on the existing endpoint.** Cheap: stop refusing `stream`, pass the SSE through (OpenAI and speaches support it). Only helps after the whole file has uploaded, so there is no live text. A small compatibility add for later; it does not meet the want.

**(c) A Pystino-native WebSocket.** Simplest protocol (binary PCM frames in, JSON events out, no base64). But a new contract every client must learn, and no existing library speaks it. Two shapes for one job.

## Decision (recommended)

**Option (a)**, as `GET /v1/realtime?intent=transcription&model=<transcription model>` with the three adapters, built in this order: (1) session core and the emulation adapter (what a speaches deployment needs, since speaches does not stream); (2) OpenAI passthrough; (3) Mistral adapter. Option (b) is a separate small follow-up.

Why (a) over (c): the wire contract exists, is documented, has client libraries, and lets Pystino sit in front of OpenAI or of another Pystino. The cost is base64 and 24 kHz PCM16 (48 KB/s raw), small next to everything else.

### Public surface

- Upgrade at `/v1/realtime`; `intent` must be `transcription`, anything else is refused before the socket opens (a conversation Realtime API is out of scope).
- Auth: `Authorization: Bearer` on the upgrade, the same principal dependency as every route; a user token, which is what Cerea's server holds. Browsers cannot set headers on a WebSocket, so **in this decision browsers do not connect to Pystino directly**; the client's server opens the socket (see "How Cerea proxies"). A browser-direct path would need an ephemeral secret route; not decided here.
- `session.created` on open (effective model, language, limits). `session.update` accepts `input_audio_transcription.{model,language,prompt}`, `input_audio_format` (`pcm16` only) and `turn_detection` (null, or `server_vad` using the emulation's own VAD). `transcription_session.update` is accepted as an alias of the old name. Unknown fields produce an `error`, not silence.
- Audio: PCM16 mono 24 kHz as in OpenAI's docs; the emulation resamples to 16 kHz for its VAD and upstream.
- With no `turn_detection` the client commits (as `gpt-live-transcribe` expects); with `server_vad` the server's VAD commits.
- Events: `input_audio_buffer.committed`, `...delta`, `...completed` (`transcript`, `usage`), `...failed`, `error`.
- **Delta semantics.** OpenAI's deltas may be revised, Mistral's never are. The contract here: `delta` text is append-only and stable (a client concatenates); `completed` carries the full text. For the emulation, stable text comes from *local agreement*: a word is emitted as a delta once two consecutive partial hypotheses agree on it (the whisper-streaming technique), at the price of one more tick of latency. The raw hypothesis is offered as an optional extension event `pystino.transcription.partial` (whole open-segment text, replace on receipt) that a composer can show greyed. Clients that read only OpenAI events never need it.

### Limits (server-side, per session)

- Maximum session length, default 30 minutes (OpenAI's own session cap for realtime, per speaches' comment citing its docs; unverified on the page I read).
- Idle timeout: no audio for 30 s closes the session normally, settled for the audio received.
- Maximum audio rate: audio received faster than 2x real time is refused, so one session cannot carry an hour of audio.
- Maximum message size 1 MB; the buffer of unprocessed audio is bounded (below).
- Concurrent sessions: a small per-principal cap and a per-deployment cap, since a CPU upstream cannot do more (settings below).
- Every limit is a close with an `error` event and a code, never a silent drop.

### Back-pressure

Never buffer unboundedly: incoming audio goes into a bounded ring (30 s). If the upstream cannot keep up (emulation lag over a threshold), the server first stops emitting partials and keeps finals, then sends `error` `transcription_lagging` and slows its reads from the socket (TCP back-pressure to the client), then closes on a hard bound. The measured floor says a loaded CPU with the medium model will hit this, so it must be designed in and tested.

### Metering and the ledger

- **Unit:** audio seconds, as for batch. One `usage_records` row per session (request id = session id), kind `transcription`, a new `ApiSurface` value `transcription_realtime` (the batch surface means "uploaded file"; the ledger and dashboards group by surface; this needs an enum migration), `audio_seconds` = audio received, computed exactly from the PCM bytes at the known rate (`audio_seconds_source` = `measured`), or the upstream's reported duration when it gives one (`upstream`, as batch prefers). The row also needs how the session ended (completed, idle, length cap, quota refused, upstream failed, client closed); an existing status/outcome column may carry it, to be checked at build time.
- **Billed on audio received**, not on what the upstream charged. Emulation can multiply the upstream's work (re-sending an open 8 s segment every second is 4.5 times the audio); on a self-hosted upstream that is free CPU the operator absorbs, on a hosted one it is money. So **partials run only on self-hosted upstreams** (`plugin_registry.is_self_hosted`); a hosted batch-only upstream gets segment-final emulation only (1x the audio). Native hosted streams cost what the user is billed.
- **Reservation against cost caps** (P50 headroom rule): at the start, reserve the minimum for a first slice (default 60 s of audio at the model's per-minute price) through the same `check_and_reserve` as batch; refused with the normal quota error **before the socket is accepted** if the headroom cannot hold it. As audio arrives, top up ahead of consumption (when under 15 s of reservation remain, reserve the next 60 s); if a top-up is refused, send `error` `quota_exceeded`, finalise what is buffered, settle and close. Never reserve past the session cap. Overshoot is at most one slice.
- **Settle on every exit path** (clean close, idle, error, disconnect, shutdown), releasing what was not used: one writer in a `finally`, as for streamed chat. If the process dies mid-session, the reservation must lapse by the engine's existing expiry (to be confirmed at build time) and the row records the seconds known at the last top-up as `estimated`.
- A model with a zero per-minute and zero token price is refused for a hosted provider, unchanged (`no_per_minute_price`); free on a self-hosted one.

### Privacy

Audio carries no text before it leaves, so nothing can be redacted in transit; the transcript is output with no placeholders to restore, as for batch. Decision: **keep batch's control, add nothing.** `transcription.allowed_under_redaction` applies at the upgrade (403 `transcription_not_allowed_under_redaction` before the socket is accepted). Routing rules (residency, zero retention, provider restrictions) apply at the upgrade exactly as for a chat model, because model and provider are known then. Redacting the transcript stream is not recommended: the rule engine works on whole texts, a delta cannot be sent before the next word is known, and a redacted `completed` would disagree with the deltas already displayed. The transcript is screened anyway when the user sends it as a chat message (it becomes a prompt on the chat path). Pystino logs no transcript text: the ledger holds seconds and outcome only, as for batch.

### How Cerea proxies

Cerea's server is the WebSocket client of Pystino and the server of the browser: browser to Cerea (Cerea's own socket, its session auth), Cerea to Pystino (`Authorization: Bearer <the user's token>`), so Pystino's groups, quotas and ledger attribute the audio to the right user. Cerea forwards audio frames and relays events, does no transcription and no metering, and needs its own per-user concurrency cap. The browser captures PCM (AudioWorklet, 24 kHz or resampled) and may render `pystino.transcription.partial` as grey text. Start/stop UI and the proxy are a later Cerea change.

### Settings

No new knobs in the first version; the defaults above are constants. The two I think unavoidable, listed rather than added:
1. `transcription.realtime_max_session_seconds` (default 1800).
2. `transcription.realtime_max_concurrent` (per deployment; the per-principal cap a fraction of it), because only the operator knows what the upstream can carry.
The idle timeout, reservation slice and rate cap stay constants until a real deployment needs them.

## Consequences

- One new route, one new surface value (migration), one session core with three adapters. The batch route is unchanged.
- The self-hosted emulation is the heaviest piece (VAD, segmenting, local agreement, back-pressure) and decides how the product feels on CPU.
- speaches' own `/v1/realtime` is not used: default-broken in this image (loopback variable), no deltas, and it would put a second VAD in series. The emulation calls its batch route only. If a later speaches emits deltas, adapter 1 can pass through.
- Tests needed: a fake upstream per adapter, a latency fixture, and an e2e run of the emulation against a real speaches on the test stack.

## Alternatives rejected

- **(c)**: a second contract for one job; loses every OpenAI client library.
- **(b) alone**: no live text.
- **Delegating live segmentation to speaches' `/v1/realtime`**: no deltas, broken by default, separate VAD, ties streaming to one engine.
- **Redacting the transcript stream**: incompatible with deltas (see Privacy).

## Open questions for the owner

1. Is "text a few seconds behind" acceptable on CPU, or should the first live target be a GPU speaches or a hosted engine? (CPU small 3 to 4 s on this loaded box, medium 7 s or more.)
2. Browser-direct streaming (needs an ephemeral secret route) or always through Cerea's server? Recommended: through the server.
3. Should hosted batch-only upstreams get segment-final emulation (1x cost, no partials) or be refused on the realtime route?
4. Billing on emulation: bill audio received (recommended) and let the operator absorb re-transcription on self-hosted upstreams?
5. Are the two settings and the 30 minute default acceptable?
6. After emulation, which native adapter first: OpenAI passthrough or Mistral Voxtral?
7. Confirm that a Pystino chained to a Pystino (ADR 0145) should pass the realtime socket through unchanged.
8. Unverified, to re-check before the adapters: OpenAI's session cap and `completed.usage` fields; Mistral's limits and price; the exact `input_audio_buffer.clear` support in the current OpenAI guide.

## Owner decisions, 2026-12-17

1. **Pystino exposes both** the WebSocket (`/v1/realtime?intent=transcription`, OpenAI Realtime transcription contract) and the existing file endpoint.
2. **No emulation.** The WebSocket is offered only for models whose upstream has a native live mode. For file-only upstreams (a local Whisper/speaches, hosted file-only engines), the WebSocket refuses with a clear error and clients use the file endpoint. If a local engine is too slow for live use, it is used as file-only. The CPU latencies measured here were incidental to this deployment.
3. **Mistral first** (multilingual): a translator from Mistral's native live WebSocket to the OpenAI contract. OpenAI passthrough is second.
4. **No new settings.** The session cap (30 min), idle timeout and concurrency limits are constants.
5. **Cerea** talks only to Pystino's WebSocket, through its own server with the user's token. It shows the live text in the composer (never auto-sent, marked as dictated) and falls back to the file route when the model has no live mode.
6. **Chained Pystinos** (ADR 0145): the downstream passes the session through to an upstream Pystino that offers it.
