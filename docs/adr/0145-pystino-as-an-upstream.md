# ADR 0145: Pystino as an upstream of Pystino

- **Status:** Accepted (owner, 2026-12-17). Released in Pystino 0.40.0 (2026-12-17; #99; backlog P37); the owner asked for it on 2026-12-17: "pystino should be offered as builtin upstream, so pystino over pystino works flawlessly".
- **Related:** ADR 0032 (provider plugins), ADR 0081 (the public model list carries no prices), ADR 0053 (price sources), ADR 0113 (privacy pipelines and routing), the memory rule "provider type is the protocol".

## Context

A gateway can already point at another Pystino through its OpenAI-compatible `/v1`, but it was treated as any OpenAI-compatible server, and that lost most of what the upstream says about its models. Found on the test stack on 2026-12-17: a fresh gateway with `GATEWAY_UPSTREAM__BASE_URL` set to another Pystino, models imported through the console's "Discover from providers", stored `supported_features = []` for `chat-multimodal`, and the chat then refused tools for it.

**Root cause.** The upstream's `GET /v1/models` carries each model's kind, limits, modalities, features, reasoning settings and names, and no price (by design, ADR 0081). Discovery parsed every entry for a price first. An entry without one became "unpriced": a bare id, from which discovery rebuilt only the kind and the limits. The modalities and features were dropped, and an import with a hand-typed price created the model from the typed price, which carries none of them. Any OpenAI-compatible server that lists features without prices (Entrim, for one) lost them the same way.

## Decision

1. **Pystino is a built-in catalogue entry of the OpenAI-compatible type, not a provider type.** `catalogue_data/providers.d/pystino.yaml` and a `pystino` plugin (`plugins/pystino.py`), like Melious or OpenRouter. No address is pre-filled; the operator types the other gateway's `/v1` and a key held on it.
2. **Discovery keeps everything a listing says, priced or not.** Modalities, features, kind and limits are read for every entry and carried onto discovered rows and imported models (for any OpenAI-compatible server). From a listing that identifies itself as a Pystino (every entry has `decision_forms` and `kind`) or a provider whose plugin is `pystino`, the Pystino-only fields are read too: display name, description, reasoning efforts, default effort and the operator's input cap. Recognising it by its listing means a provider seeded from `GATEWAY_UPSTREAM__*`, which names no plugin, is read the same way and **no new setting is needed**.
3. **Prices stay the downstream operator's.** The upstream publishes none; the downstream imports each model with a price typed on the row (`manual`) and bills from it. Exposing prices to authenticated callers is not part of this decision (see Alternatives).
4. **Re-sync is the model page's existing probe button.** For a model behind a Pystino provider, the probe reads the upstream's listing and proposes every value that now differs (limits, reasoning settings, new features, modalities). It writes nothing; the administrator reviews it in the form and saves. Features are only added, never removed.
5. **Both hops run their own privacy rules and their own accounting** (below). Nothing is forwarded between them but the request and the response.

## How the two hops behave

**Privacy.** The downstream's rules run first, then the request goes out; the upstream sees only the text the downstream's rules left, and applies its own pipelines to that, for its own caller (the key the downstream holds), on its own models.

| Downstream rule | Upstream sees | Caller gets |
|---|---|---|
| anonymise and restore | placeholders (`<EMAIL_ADDRESS_...>`), then its own rules on top | the original value restored by the downstream |
| redact | the redacted text | the redacted text |
| block | nothing: refused before anything leaves | the downstream's refusal |
| upstream rule redacts | what the downstream sent, redacted again | the redacted text (not restorable: the downstream never saw the value) |
| upstream rule blocks | its refusal | the upstream's refusal, status and message passed through (403 `routing_refused`) |

Verified on two real gateways on 2026-12-17: an email anonymised downstream and a phone number redacted upstream both reached the model as placeholders and the email came back restored; an IBAN blocked upstream was refused to the downstream's caller with the upstream's message. Residency and zero-retention rules see the provider's region as unknown, because where a request runs is decided by the upstream and its providers; an operator who knows can set it in a catalogue override.

**Accounting.** Each gateway records every call against its own user and group and applies its own quotas. Tokens agree on both ledgers (5 chat calls of 1M/0.5M tokens each: 4M/2M on both). Money differs by design: the downstream's cost is its own price (1/2 per million), the upstream's is its own (3/15). The upstream reports **no cost on its responses** (no `billing_cost`, no `usage.cost`), so the plugin does not claim authoritative cost and *provider reported* billing is not offered; the downstream bills from its configured prices. An upstream quota refusal arrives at the downstream's caller as a 429 with the upstream's message, and the downstream records the attempt with no tokens.

## What passes through

Verified over two real gateways: chat, streaming (usage on the last chunk, `reasoning_content` deltas), tool definitions (received by the model behind both hops), image input, embeddings, and the privacy refusals above. By construction and unit test, unchanged: rerank, OCR, search, transcription, image generation and both Decisions forms (the plugin declares both paths). Not run end to end: image generation, OCR, search, transcription, rerank, decisions.

**What cannot pass through.** The upstream's cost (not reported). Its prices (not in the public list). The downstream's `x-bill-to` and tag headers (they name the downstream's groups). The upstream's aliases look like ordinary models. A model removed upstream is noticed only when the probe is run (or a call fails): there is no background sync.

## Alternatives considered

- **A new provider type "pystino".** Rejected: the type is the protocol (owner rule); the differences are catalogue quirks.
- **A setting (`GATEWAY_UPSTREAM__PLUGIN`) or a startup probe to mark the seeded provider.** Rejected: a new knob for something the listing already says, and a network call in a migration.
- **Expose prices on `/v1/models` to authenticated callers, or report cost on responses**, so that a downstream could import prices and bill pass-through. Not done: it widens the API of every gateway, and it needs a decision about what a reseller is shown (the upstream's cost to its own caller is that caller's price, not a figure to resell on). Worth its own ADR if pass-through billing between gateways is wanted.
- **Overwrite existing models on re-discovery.** Rejected: it would undo what an administrator set; the proposal-then-save flow is the one the self-hosted probe already uses.

## Consequences

- A discovered or imported model from any OpenAI-compatible server now carries the features and modalities its listing states; a previously imported model keeps what it has (the probe on a Pystino provider proposes the difference).
- The console model page shows **Update from the other gateway** for models behind a Pystino provider (type chosen in the console, since the seeded provider names no plugin).
- Open: pass-through billing between gateways (above); an end-to-end run of the surfaces not exercised here.

## Amendment, 2026-12-17 (owner): costs come from the upstream Pystino

In this scenario the upstream Pystino is authoritative for cost. It reports, to the gateway that calls it, what it charged for each request: the cost it computed with its own prices. The downstream bills from that reported cost (provider-reported billing, as for Melious and OpenRouter), not from a price typed at import. The downstream never looks past its upstream: how the upstream itself is billed by its own providers is not its concern and is never exposed. To be built as the next step of P37.
